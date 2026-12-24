#!/usr/bin/env bash
# run-lab-vm.sh - boot the NemesIIS lab VM with QEMU/KVM.
#
# The VM is deliberately vulnerable. It is attached to QEMU's user-mode
# network with a single forwarded port bound to 127.0.0.1, so nothing on
# your LAN or the internet can reach it. Do not change that without
# understanding the consequences.
#
# usage:
#   ./run-lab-vm.sh /path/to/SERVER_EVAL_x64FRE_en-us.iso
#   ./run-lab-vm.sh <iso> --gui          # add a VNC display on :0
#
# After the unattended install (~15-25 min) the host can reach IIS at
#   http://127.0.0.1:8080/            default page
#   http://127.0.0.1:8080/lab-report.txt   versions + WinSxS candidates
set -euo pipefail
cd "$(dirname "$0")"

ISO="${1:?usage: $0 <windows-server-2022-eval.iso> [--gui]}"
DISK="${DISK:-nemeslab.qcow2}"
TOOLS="${TOOLS:-tools.iso}"
MEM="${MEM:-4096}"
SMP="${SMP:-2}"

[[ -f "$TOOLS" ]] || ./build-tools-iso.sh "$TOOLS"
[[ -f "$DISK" ]]  || qemu-img create -f qcow2 "$DISK" 40G >/dev/null

display=(-display none)
if [[ "${2:-}" == "--gui" ]]; then
  display=(-vnc 127.0.0.1:0 -display none)
  echo "VNC on 127.0.0.1:5900"
fi

echo "disk:  $DISK"
echo "tools: $TOOLS"
echo "http:  http://127.0.0.1:8080/"
echo "to watch the console headless:"
echo "  echo 'screendump /tmp/vm.ppm' | nc -U /tmp/nemeslab-monitor.sock"
echo "to shut down cleanly:"
echo "  echo 'system_powerdown' | nc -U /tmp/nemeslab-monitor.sock"

exec qemu-system-x86_64 \
  -name nemeslab \
  -machine q35 -enable-kvm -cpu host -smp "$SMP" -m "$MEM" \
  -drive file="$DISK",if=ide,format=qcow2 \
  -cdrom "$ISO" \
  -drive file="$TOOLS",media=cdrom,format=raw \
  -boot order=dc \
  -nic user,model=e1000,hostfwd=tcp:127.0.0.1:8080-:80 \
  -monitor unix:/tmp/nemeslab-monitor.sock,server,nowait \
  "${display[@]}"
