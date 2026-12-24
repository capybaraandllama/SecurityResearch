#!/usr/bin/env bash
# Build and start the PHP2Shell lab range.
#
#   ./build-range.sh              # Apache 2.4 + PHP 8.4.26 (vulnerable), 8.4.27 (fixed)
#   ./build-range.sh --start 8.4.26
#   ./build-range.sh --start 8.4.27
#   ./build-range.sh --stop
#
# Everything installs under $P2S_PREFIX (default ~/.local/p2s). No root needed:
# Apache listens on 8080 and runs as the invoking user.
set -euo pipefail

PREFIX="${P2S_PREFIX:-$HOME/.local/p2s}"
WORK="${P2S_WORK:-$PREFIX/build}"
PORT="${P2S_PORT:-8080}"
HERE="$(cd "$(dirname "$0")" && pwd)"

APR=apr-1.7.6
APRU=apr-util-1.6.6
PCRE=pcre2-10.45
HTTPD=httpd-2.4.72
PHPV=(8.4.26 8.4.27)

fetch() { [ -f "$1" ] || curl -sSLO "$2"; }

build() {
  mkdir -p "$WORK" "$PREFIX"
  cd "$WORK"
  fetch $APR.tar.gz https://dlcdn.apache.org/apr/$APR.tar.gz
  fetch $APRU.tar.gz https://dlcdn.apache.org/apr/$APRU.tar.gz
  fetch $PCRE.tar.gz https://github.com/PCRE2Project/pcre2/releases/download/$PCRE/$PCRE.tar.gz
  fetch $HTTPD.tar.gz https://dlcdn.apache.org/httpd/$HTTPD.tar.gz
  for v in "${PHPV[@]}"; do
    fetch php-$v.tar.gz https://www.php.net/distributions/php-$v.tar.gz
  done
  for t in $APR $APRU $PCRE $HTTPD; do [ -d $t ] || tar xzf $t.tar.gz; done
  for v in "${PHPV[@]}"; do [ -d php-$v ] || tar xzf php-$v.tar.gz; done

  if [ ! -x "$PREFIX/apr/bin/apr-1-config" ]; then
    (cd $APR && ./configure --prefix="$PREFIX/apr" --disable-static && make -j"$(nproc)" && make install)
  fi
  if [ ! -x "$PREFIX/apr-util/bin/apu-1-config" ]; then
    (cd $APRU && ./configure --prefix="$PREFIX/apr-util" --with-apr="$PREFIX/apr" && make -j"$(nproc)" && make install)
  fi
  if [ ! -x "$PREFIX/pcre2/bin/pcre2-config" ]; then
    (cd $PCRE && ./configure --prefix="$PREFIX/pcre2" --disable-static --enable-pcre2-8 --disable-pcre2-16 --disable-pcre2-32 && make -j"$(nproc)" && make install)
  fi
  export PATH="$PREFIX/pcre2/bin:$PATH"
  if [ ! -x "$PREFIX/httpd/bin/httpd" ]; then
    (cd $HTTPD && ./configure --prefix="$PREFIX/httpd" \
        --with-apr="$PREFIX/apr" --with-apr-util="$PREFIX/apr-util" --with-pcre="$PREFIX/pcre2" \
        --enable-so --enable-mpms-shared=prefork --with-mpm=prefork --with-port=$PORT \
        && make -j"$(nproc)" && make install)
  fi

  mkdir -p "$PREFIX/mods" "$PREFIX/logs"
  for v in "${PHPV[@]}"; do
    d="php${v//./}"
    if [ ! -f "$PREFIX/mods/libphp-$v.so" ]; then
      (cd php-$v && ./configure --prefix="$PREFIX/$d" \
          --with-apxs2="$PREFIX/httpd/bin/apxs" \
          --disable-all --enable-session --enable-cli --enable-cgi \
          --with-config-file-path="$PREFIX/$d/etc" --without-pear \
          && make -j"$(nproc)" && make install \
          && cp "$PREFIX/httpd/modules/libphp.so" "$PREFIX/mods/libphp-$v.so")
    fi
  done
}

write_conf() {
  local v="$1"; shift
  local ini="${1:-$HERE/php.ini}"; shift || true
  mkdir -p "$PREFIX/$v/htdocs" "$PREFIX/$v/logs"
  cp "$HERE/www/index.php" "$PREFIX/$v/htdocs/index.php"
  cp "$ini" "$PREFIX/$v/php.ini"
  cp "$HERE/httpd.conf.template" "$PREFIX/$v/httpd.conf"
  # --set key=value overrides on the copied php.ini (mitigation experiments)
  while [ $# -gt 0 ]; do
    key="${1%%=*}"; val="${1#*=}"
    sed -i "s|^[; ]*${key} *=.*|${key} = ${val}|" "$PREFIX/$v/php.ini"
    shift
  done
  sed -i \
    -e "s|@PREFIX@|$PREFIX|g" \
    -e "s|@PHPVER@|$v|g" \
    -e "s|@USER@|$(id -un)|g" \
    -e "s|@PORT@|$PORT|g" \
    "$PREFIX/$v/httpd.conf"
}

start() {
  local v="${1:-8.4.26}"; shift || true
  [ -f "$PREFIX/mods/libphp-$v.so" ] || { echo "PHP $v is not built yet; run without --start first" >&2; exit 1; }
  write_conf "$v" "" "$@"
  "$PREFIX/httpd/bin/httpd" -f "$PREFIX/$v/httpd.conf" -k start
  sleep 1
  echo "range up: http://127.0.0.1:$PORT/  (PHP $v, mod_php, one prefork worker)"
  echo "logs:     $PREFIX/$v/logs/error_log"
}

stop() {
  for v in "${PHPV[@]}"; do
    [ -f "$PREFIX/$v/httpd.conf" ] && "$PREFIX/httpd/bin/httpd" -f "$PREFIX/$v/httpd.conf" -k stop 2>/dev/null || true
  done
  echo "range stopped"
}

case "${1:-}" in
  --start) shift; start "$@" ;;
  --start-fixed) start 8.4.27 ;;
  --stop) stop ;;
  "") build ;;
  *) echo "usage: $0 [--start <8.4.26|8.4.27> [--set key=value ...] | --start-fixed | --stop]" >&2; exit 2 ;;
esac
