# detection/ — what is in this directory

Everything runs unprivileged, on loopback, with fake credentials. Start with
`../LAB-GUIDE.md`; this file is the map.

| File | What it is | Proven by |
|---|---|---|
| `cluster-up.sh` | Starts a real `etcd` + `kube-apiserver` with the audit policy, then applies the RBAC and the baseline tenant. Downloads the two binaries (95 MB) on first run. | run end to end on 2026-12-31; the log it produced is `sample-audit.log` |
| `cluster-down.sh` | Stops both processes and keeps the audit log. | run on 2026-12-31 |
| `replay-spot-ttps.sh` | The intruder, as the `spot-ops` principal: three pods with the published name prefixes, the Secrets in both namespaces, then the cluster-scoped inventory. | run against the lab server on 2026-12-31, twice — once with the prefixes, once without |
| `audit-policy.yaml` | The policy the API server boots with. Secrets at `Metadata`, pod creation at `RequestResponse`, everything else at `Metadata`, ordered so the first match wins. | the API server refuses to start with an invalid policy; it started |
| `rbac-lab.yaml` | Namespaces, the `spot-user` Role, the cluster-scoped `estate-lister`, and the `monitor` principal that reads Secrets legitimately. | accepted by the server (`apply --dry-run=server`) |
| `baseline.yaml` | Six Secrets and three ordinary pods, so the log contains a healthy tenant as well as an intrusion. | accepted by the server |
| `triage_k8s_audit.py` | Reads a JSON-lines audit log, groups by principal, scores the behaviour, prints the verdict with the evidence in time order. `--json`, `--include-system`, `--selftest`. | 13 assertions pass on both bundled logs |
| `sample-audit.log` | **A real capture**: the audit log of one full lab run — benign baseline, `monitor`'s two Secret reads, the `spot-ops` intrusion — trimmed to the human principals plus 25 of the API server's own events. | it is the file the triage run above was taken from |
| `sample-audit-synthetic.log` | **Not a capture.** The same behaviour under different names and a different principal (`svc-sync`), with no IOC prefix anywhere. It exists to prove the triage detects behaviour rather than indicators. | the selftest ranks `svc-sync` first, with zero IOC matches |
| `sigma/k8s-secret-enumeration.yml` | The behavioural rule, with a `filter_known` list that is deliberately the weak point. | parses; schema keys, UUID and single condition checked. **Not compiled** — `sigma-cli` is not installed here |
| `sigma/k8s-spot-ioc-pod-prefix.yml` | The easy rule, the one task 4 of the guide breaks on purpose. | same |
| `hunting-queries.md` | `jq` and Python queries for each question, each with the output it actually produced. | every query was run against `sample-audit.log` |
| `lab-validate.sh` | Runs the checks above in one go: objects accepted by the server, policy order, triage selftest. Skips the server checks, without failing, when no cluster is running. | run on 2026-12-31: "lab validates" |

## Run artefacts, not in git

`.bin/` (the downloaded binaries), `etcd-data/`, `certs/`, `audit/`, `tokens.csv`, `sa.key`,
`sa.pub`, `*.log`, `*.pid`. The `.gitignore` beside this file covers them; `sample-audit.log`
is the one log that is committed, because it is the lab's evidence.

## What was not executed

- **The Sigma rules were not compiled or run through a backend.** `sigma-cli` is not
  installed in the environment this lab was built in, so the rules were validated
  structurally (YAML, required keys, UUID, one condition each) and by the queries they map
  to. A reader with `sigma-cli` can compile them; this file says so rather than implying a
  test that did not happen.
- **No container runtime was involved.** The lab was built and run without Docker, kind or
  k3d: `cluster-up.sh` runs the two control-plane binaries directly. The audit policy and
  the replay script are unchanged if you run them against a full cluster.
