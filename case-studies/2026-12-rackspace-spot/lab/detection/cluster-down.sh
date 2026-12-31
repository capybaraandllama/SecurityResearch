#!/usr/bin/env bash
# Stop the lab. The audit log is kept: it is the evidence.
set -uo pipefail
cd "$(dirname "$0")"
for p in .apiserver.pid .etcd.pid; do
   if [ -f "$p" ]; then
      pid=$(cat "$p")
      kill "$pid" 2>/dev/null && echo "stopped $(basename "$p" .pid) (pid $pid)"
      rm -f "$p"
   fi
done
echo "audit log kept at $(pwd)/audit/audit.log ($(wc -l < audit/audit.log 2>/dev/null || echo 0) events)"
