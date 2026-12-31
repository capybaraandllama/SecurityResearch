#!/usr/bin/env bash
# Play the intruder, with the credential the incident's notification describes: a real
# principal, holding real but limited rights, doing nothing the API forbids.
#
#   ./replay-spot-ttps.sh            # against the local lab API server
#   APISERVER=... TOKEN=... ./replay-spot-ttps.sh    # against any cluster where the
#                                                    # RBAC in rbac-lab.yaml is applied
#
# The pod names carry the prefixes Rackspace published as indicators (`i1`, `glm-`, `probe`)
# so that the log matches the real incident. They are the *only* thing that makes the easy
# rule work -- see LAB-GUIDE.md task 4, where you take them away.
set -euo pipefail
APISERVER="${APISERVER:-https://127.0.0.1:6443}"
TOKEN="${TOKEN:-spot-ops-token}"
K="kubectl --server=${APISERVER} --insecure-skip-tls-verify --token=${TOKEN}"

echo "1. plant workloads, one namespace at a time"
$K -n web      run i1-enum-0      --image=alpine:3.20 --restart=Never
$K -n web      run glm-collect-1  --image=alpine:3.20 --restart=Never
$K -n payments run probe-2        --image=alpine:3.20 --restart=Never

echo "2. read the Secrets in every namespace the credential can see"
$K -n web      get secrets
$K -n payments get secrets
$K -n web      get secret stripe-api-key -o name

echo "3. size the estate"
$K get nodes
$K -n web get pvc
$K get pv

echo
echo "done. the audit log now holds the whole sequence; triage it with:"
echo "  ./triage_k8s_audit.py audit/audit.log"
