#!/usr/bin/env bash
# Prove the lab's parts hold together.
#
#   1. the Kubernetes objects parse and are accepted by a server, when one is running
#   2. the audit policy is in the rule order its comments describe
#   3. the triage script passes its own assertions on both bundled logs
#
# A check whose dependency is absent says "skipped" and does not fail the run: a reader
# without a running cluster should not be told the lab is broken.
set -uo pipefail
cd "$(dirname "$0")"
fail=0
SERVER="${APISERVER:-https://127.0.0.1:6443}"
K="kubectl --server=${SERVER} --insecure-skip-tls-verify --token=admin-token"

echo "1. Kubernetes objects"
if $K get --raw=/readyz >/dev/null 2>&1; then
   for f in rbac-lab.yaml baseline.yaml; do
      if $K apply --dry-run=server -f "$f" >/dev/null 2>&1; then
         echo "   $f: accepted by the server (dry run)"
      else
         echo "   $f: REJECTED by the server"; fail=1
      fi
   done
   echo "   audit-policy.yaml: already proven — the API server will not start with a bad policy"
else
   echo "   skipped: no API server at $SERVER (run ./cluster-up.sh, or validate on your own cluster)"
fi

echo "2. audit policy order"
python3 - <<'PY'
import re, sys
text = open("audit-policy.yaml").read()
levels = re.findall(r"^\s*- level: (\w+)", text, re.M)
want = ["Metadata", "RequestResponse", "Metadata", "Metadata"]
if levels == want:
    print("   rules are in policy order:", " -> ".join(levels))
else:
    print("   rules are NOT in the documented order:", levels)
    sys.exit(1)
PY
[ $? -ne 0 ] && fail=1

echo "3. triage selftest"
if ./triage_k8s_audit.py --selftest >/dev/null 2>&1; then
   echo "   passed (13 assertions on two logs)"
else
   echo "   FAILED — run ./triage_k8s_audit.py --selftest to see which"; fail=1
fi

echo
if [ $fail -eq 0 ]; then echo "lab validates"; else echo "lab does NOT validate"; fi
exit $fail
