#!/usr/bin/env bash
# Boot a real Kubernetes API server with audit logging, as unprivileged processes.
#
#   ./cluster-up.sh          # download the two binaries if needed, start, apply the lab's RBAC
#   ./replay-spot-ttps.sh    # then play the intruder
#   ./cluster-down.sh        # stop everything; audit/audit.log stays behind
#
# What this runs, and what it does not:
#   etcd + kube-apiserver   real, and these are the components that write the audit log
#   no kubelet, no scheduler, no controller-manager
# Pods are created and never start. That is deliberate: the lab is about what the API
# server records, and a two-binary control plane runs anywhere without root, a container
# runtime or 2 GB of disk. If you would rather have a full cluster, the same audit policy
# and the same replay script work against kind or k3d — see LAB-GUIDE.md.
set -euo pipefail
cd "$(dirname "$0")"

K8S_VERSION="${K8S_VERSION:-v1.38.0}"
ETCD_VERSION="${ETCD_VERSION:-3.5.21}"
APISERVER_PORT="${APISERVER_PORT:-6443}"
BIN="./.bin"

need() { command -v "$1" >/dev/null || { echo "missing: $1 — install it first" >&2; exit 1; }; }
need kubectl
need curl
need openssl

mkdir -p "$BIN" audit certs

# ---------- binaries ----------
if [ ! -x "$BIN/kube-apiserver" ]; then
   echo "fetching kube-apiserver $K8S_VERSION (95 MB)"
   curl -sSL -o "$BIN/kube-apiserver" \
     "https://dl.k8s.io/release/${K8S_VERSION}/bin/linux/amd64/kube-apiserver"
   chmod +x "$BIN/kube-apiserver"
fi
if [ ! -x "$BIN/etcd" ]; then
   echo "fetching etcd $ETCD_VERSION"
   curl -sSL -o "$BIN/etcd.tgz" \
     "https://github.com/etcd-io/etcd/releases/download/v${ETCD_VERSION}/etcd-v${ETCD_VERSION}-linux-amd64.tar.gz"
   tar xzf "$BIN/etcd.tgz" -C "$BIN" --strip-components=1 "etcd-v${ETCD_VERSION}-linux-amd64/etcd"
   rm -f "$BIN/etcd.tgz"
fi

# ---------- credentials for the lab principals ----------
# Three static tokens. Static token auth is a lab convenience, not a recommendation:
# a real cluster authenticates with OIDC, certificates or bound service-account tokens.
[ -f tokens.csv ] || cat > tokens.csv <<'TOKENS'
admin-token,admin,1000,system:masters
spot-ops-token,spot-ops,1001,
monitor-token,monitor,1002,
TOKENS

# The API server signs service-account tokens with these. Nothing in the lab mints one;
# the flag pair is required for the server to start.
[ -f sa.key ] || openssl genrsa -out sa.key 2048 2>/dev/null
[ -f sa.pub ] || openssl rsa -in sa.key -pubout -out sa.pub 2>/dev/null

# ---------- etcd ----------
if [ -f .etcd.pid ] && kill -0 "$(cat .etcd.pid)" 2>/dev/null; then
   echo "etcd already running (pid $(cat .etcd.pid))"
else
   rm -rf etcd-data
   "$BIN/etcd" --data-dir=./etcd-data \
      --listen-client-urls=http://127.0.0.1:2379 \
      --advertise-client-urls=http://127.0.0.1:2379 \
      --listen-peer-urls=http://127.0.0.1:2380 > etcd.log 2>&1 &
   echo $! > .etcd.pid
   for _ in $(seq 1 30); do
      curl -sS -m 2 http://127.0.0.1:2379/version >/dev/null 2>&1 && break
      sleep 1
   done
   curl -sS -m 2 http://127.0.0.1:2379/version >/dev/null || { echo "etcd did not start; see etcd.log" >&2; exit 1; }
   echo "etcd up (pid $(cat .etcd.pid))"
fi

# ---------- the API server ----------
if [ -f .apiserver.pid ] && kill -0 "$(cat .apiserver.pid)" 2>/dev/null; then
   echo "kube-apiserver already running (pid $(cat .apiserver.pid))"
else
   # Each boot starts a clean log. The previous one is kept beside it: a lab run that
   # appends to yesterday's evidence makes every count in the guide wrong.
   if [ -s audit/audit.log ]; then
      mv audit/audit.log "audit/audit.$(date +%H%M%S).log"
      echo "previous audit log kept as audit/audit.$(ls -1 audit | tail -1 | sed 's/audit\.//;s/\.log//').log"
   fi
   "$BIN/kube-apiserver" \
      --etcd-servers=http://127.0.0.1:2379 \
      --secure-port="$APISERVER_PORT" \
      --bind-address=127.0.0.1 \
      --advertise-address=127.0.0.1 \
      --endpoint-reconciler-type=none \
      --cert-dir=./certs \
      --service-account-issuer=https://kubernetes.default.svc \
      --service-account-key-file=./sa.pub \
      --service-account-signing-key-file=./sa.key \
      --api-audiences=kubernetes.default.svc \
      --authorization-mode=RBAC \
      --token-auth-file=./tokens.csv \
      --audit-policy-file=./audit-policy.yaml \
      --audit-log-path=./audit/audit.log \
      --audit-log-format=json \
      --audit-log-maxsize=50 \
      --audit-log-maxbackup=2 \
      --disable-admission-plugins=ServiceAccount \
      > apiserver.log 2>&1 &
   echo $! > .apiserver.pid
   for _ in $(seq 1 60); do
      kubectl --server="https://127.0.0.1:${APISERVER_PORT}" --insecure-skip-tls-verify \
              --token=admin-token get --raw=/readyz >/dev/null 2>&1 && break
      sleep 1
   done
   echo "kube-apiserver up (pid $(cat .apiserver.pid))"
fi

# Two flags need explaining, because both are consequences of running without the rest of
# the control plane:
#   --disable-admission-plugins=ServiceAccount  pods normally need a default ServiceAccount,
#       which the (absent) controller-manager would create.
#   --endpoint-reconciler-type=none             the default reconciler refuses a loopback
#       advertise address, which is what a laptop has.

# ---------- the lab's access model and its baseline ----------
K="kubectl --server=https://127.0.0.1:${APISERVER_PORT} --insecure-skip-tls-verify"
$K --token=admin-token apply -f rbac-lab.yaml >/dev/null
$K --token=admin-token apply -f baseline.yaml >/dev/null
echo "RBAC and baseline applied"

# The legitimate Secret reads that make the exercise honest: if the log held no benign
# reads, "someone read a Secret" would be a rule with no false positives to weigh.
$K --token=monitor-token -n web get secrets >/dev/null
$K --token=monitor-token -n web get secret db-credentials >/dev/null
echo "monitoring principal read two Secrets (the false positive)"

echo
echo "audit log: $(pwd)/audit/audit.log"
echo "next:      ./replay-spot-ttps.sh    then   ./triage_k8s_audit.py audit/audit.log"
