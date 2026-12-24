#!/usr/bin/env bash
# build-tools-iso.sh - pack autounattend.xml + setup.ps1 into a small ISO.
#
# Windows Setup looks for Autounattend.xml on the root of any removable
# drive, so this second CD-ROM is what makes the install hands-off. The same
# ISO carries setup.ps1, which FirstLogonCommands runs from whichever drive
# letter Windows assigns (D:..H:).
#
# usage: ./build-tools-iso.sh [output.iso]
set -euo pipefail
cd "$(dirname "$0")"
out="${1:-tools.iso}"

command -v xorriso >/dev/null || { echo "xorriso not installed" >&2; exit 1; }

rm -f "$out"
xorriso -as mkisofs \
  -volid LABTOOLS \
  -J -R \
  -o "$out" \
  autounattend.xml setup.ps1
echo "built $(pwd)/$out"
xorriso -indev "$out" -find / -type f -exec lsdl 2>/dev/null || true
