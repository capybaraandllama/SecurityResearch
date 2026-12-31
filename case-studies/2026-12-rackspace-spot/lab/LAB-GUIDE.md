# Lab: finding a stolen credential in a Kubernetes audit log

**Course case study — 4th year undergraduate security module**
Module fit: host and cloud internals · Lab time: 90 minutes · Runs as an unprivileged user
Companion to `../SUMMARY.md` (the incident) and `../timeline.csv` (the public record)

---

## What this lab is

The Rackspace Spot intrusion had no vulnerability in it. The intruder used a leaked
credential through the platform's own API, doing what any tenant could do: create pods, read
Kubernetes Secrets, list nodes and volumes. Nothing about those requests is malformed, and
nothing about them is refused — which is why the only witness is the API server's audit
log, and why this lab is a detection lab rather than an exploit lab.

You will run a **real `kube-apiserver` and `etcd`** as unprivileged processes, with a real
audit policy, play the intruder against them, and then find the intrusion from the log
alone — first with an indicator that the intruder can change, then with behaviour that they
cannot.

**What it proves:** that identity-based intrusions leave a complete API-level record, and
that the rule you write first is the one that will fail.

### What this lab does not do

- **No kubelet and no scheduler.** Pods are created and never start. This is deliberate: the
  components that write the audit log are the API server and etcd, and a two-binary control
  plane runs anywhere without root, a container runtime, or a 2 GB image pull. If your
  teaching cluster uses kind or k3d, everything in `detection/` works against it unchanged —
  point `APISERVER` and `TOKEN` at it and skip `cluster-up.sh`.
- **No real credentials.** The three tokens are static files with obvious names, the Secret
  values are the string `not-a-real-secret`, and nothing talks to the internet after the
  binaries are downloaded.
- **No attacker infrastructure.** The published indicators are reproduced as pod-name
  prefixes; the address block from the incident is discussed but not simulated, because
  `sourceIPs` here will always be `127.0.0.1`.

### Rules of the lab

Everything runs on the machine in front of you, on loopback, with fake credentials. Do not
point `replay-spot-ttps.sh` at a cluster you do not own: the script's only protection is the
`APISERVER` variable, and it will happily create pods in any cluster you give it.

---

## Before you start

```bash
kubectl version --client     # any recent client
python3 --version            # 3.8 or later
curl --version >/dev/null ; openssl version
jq --version                 # optional, for the hunting queries
```

`cluster-up.sh` downloads `kube-apiserver` (95 MB, from `dl.k8s.io`) and `etcd` (from the
etcd GitHub releases) into `detection/.bin/`, which is git-ignored.

---

## Part 1 — Boot a control plane and watch it write (15 min)

```bash
cd lab/detection
./cluster-up.sh
```

The script starts etcd, then the API server, then applies `rbac-lab.yaml` and
`baseline.yaml`, then has the `monitor` principal read two Secrets. Read what it started:

```bash
tail -5 apiserver.log
wc -l audit/audit.log
```

**Question 1.1.** The log already holds several hundred events and nobody has attacked
anything. Who wrote them?

<details><summary>Answer</summary>

`system:apiserver` — the API server's own informers, each of which opens a `watch` on a
resource. On a freshly started server the watchers dominate the log. That is the baseline
against which "a principal appeared" has to be judged, and it is why the triage script
ignores every `system:` principal unless you ask it not to.

</details>

Look at one event:

```bash
jq -c 'select(.user.username=="admin")' audit/audit.log | head -1 | jq .
```

Note the fields you will live in for the rest of the lab: `verb`, `objectRef.resource`,
`objectRef.namespace`, `objectRef.name`, `user.username`, `sourceIPs`, `responseStatus.code`,
and — because the policy asked for it — `requestObject`.

---

## Part 2 — Read the policy before you run the attack (20 min)

`audit-policy.yaml` decides what exists to be detected. Three things to notice:

1. **First match wins.** The rules are ordered, and the catch-all is last.
2. **Secrets are recorded at `Metadata`.** The log says who read which Secret, and nothing
   about what was in it.
3. **Pod creation is recorded at `RequestResponse`.** The request body carries the pod's name
   and image, which is what turns "a create happened" into evidence.

**Exercise 2.1 (the cost of a generous policy).** Change the secrets rule to
`RequestResponse`, restart, and read one Secret two ways — once the way `kubectl` reads it,
and once the way a script with a token reads it:

```bash
./cluster-down.sh
sed -i '0,/level: Metadata/s//level: RequestResponse/' audit-policy.yaml   # the secrets rule only
./cluster-up.sh
kubectl --server=https://127.0.0.1:6443 --insecure-skip-tls-verify --token=admin-token \
        -n web get secret db-credentials -o name                      # kubectl's way
curl -sk -H "Authorization: Bearer admin-token" \
        https://127.0.0.1:6443/api/v1/namespaces/web/secrets/db-credentials   # a script's way
jq -r 'select(.objectRef.resource=="secrets" and .verb=="get"
              and .responseStatus.code==200 and .level=="RequestResponse")
       | [.user.username, .objectRef.name, (.responseObject.kind // "?"),
          (.responseObject.data.password // "no data in the log")] | @tsv' audit/audit.log
sed -i '0,/level: RequestResponse/s//level: Metadata/' audit-policy.yaml   # put it back
./cluster-down.sh && ./cluster-up.sh
```

Measured, the two reads produce different logs:

```
admin	db-credentials	Table	no data in the log        <- kubectl asked for a table
admin	db-credentials	Secret	bm90LWEtcmVhbC1zZWNyZXQ=  <- curl asked for the object
```

**Hand in:** the decoded value of the `password` key (`bm90LWEtcmVhbC1zZWNyZXQ=` is base64 for
`not-a-real-secret`), and one paragraph on why an audit log that contains the contents of
Secrets is a worse problem than the one it was meant to catch.

<details><summary>Answer</summary>

At `RequestResponse` the API server writes **the response the client asked for**. `kubectl`
asks for a server-side table, so the log gets a table; a `curl` with the same token asks for
the object, so the log gets the Secret, base64 and all — and base64 is not encryption. In
this lab the value is fake. In a real cluster the attacker's cheapest move becomes "read the
audit log", which is usually shipped to a SIEM, copied to a ticket and archived somewhere
less protected than the Secret store it describes.

The lesson is narrower than "the log leaks": the log leaks whatever any client chose to
request, so you cannot reason about it from the policy alone — the `Accept` header decides.
`Metadata` gives the detection this incident needs (who, what, when) without moving the
secret at all.

</details>

---

## Part 3 — Play the intruder (10 min)

```bash
./replay-spot-ttps.sh
```

The script uses the `spot-ops` token — a principal with exactly the rights a Spot customer's
automation held: create pods, read Secrets, list the estate. It plants three pods whose
names carry the prefixes Rackspace published as indicators (`i1`, `glm-`, `probe`), lists
Secrets in both namespaces, reads one by name, then lists nodes, PVCs and PVs.

**Question 3.1.** Find the moment the intruder started. What is the first event in the log
that is theirs, and what did the API server answer?

```bash
jq -r 'select(.user.username=="spot-ops") | [.requestReceivedTimestamp[11:23], .verb, .objectRef.resource, (.objectRef.namespace // "-"), .responseStatus.code] | @tsv' audit/audit.log
```

<details><summary>Answer</summary>

The first event is a `create` of `pods` in `web`, answered **201**. Nobody was denied
anything: every request in the sequence was authorised, because the credential was
legitimate. The log contains no `403` at all — a hunt that watches for `Forbidden` would
have missed this incident entirely.

</details>

---

## Part 4 — Detect it, then break your own rule (30 min)

```bash
./triage_k8s_audit.py audit/audit.log
```

**Exercise 4.1.** The script ranks principals and prints a verdict. Write down, in one
sentence each, why `spot-ops` outranks `monitor`, and why `monitor` is in the report at all.

**Exercise 4.2 (the easy rule, and its failure).** Write a rule — in `jq`, in Python, or as
a Sigma rule using `sigma/k8s-spot-ioc-pod-prefix.yml` as a model — that fires on the
intruder's pods. Now run the replay again with the prefixes gone:

```bash
./cluster-down.sh && ./cluster-up.sh          # quiet log, same RBAC
sed 's/i1-enum-0/cache-warmer-1/; s/glm-collect-1/metrics-agent-2/; s/probe-2/sync-job-3/' \
    replay-spot-ttps.sh > /tmp/replay-renamed.sh
bash /tmp/replay-renamed.sh
jq -r 'select(.user.username=="spot-ops" and .verb=="create") | .objectRef.name' audit/audit.log
```

Your rule fires on none of them. **Hand in:** the rule, the run that defeats it, and the
rewrite that catches the renamed run without matching `monitor`'s reads.

<details><summary>Answer</summary>

The rewrite drops the name check and scores behaviour: the same principal reads Secrets in
more than one namespace, creates pods, and lists cluster-scoped inventory within a short
window. `sample-audit-synthetic.log` is exactly that test case — same behaviour, different
names, different principal, no IOC prefix — and the selftest shows the script ranking
`svc-sync` first anyway:

```bash
./triage_k8s_audit.py sample-audit-synthetic.log
./triage_k8s_audit.py --selftest
```

`monitor` survives the rewrite because a baseline of "who reads Secrets every day" is part
of the rule, not a filter bolted on afterwards. In a real cluster that baseline comes from
the identity provider or from four weeks of the same log.

</details>

**Exercise 4.3.** The two Sigma rules in `sigma/` are one easy rule and one hard one. Run
the query each of them maps to against the log and compare their false-positive counts on
the `monitor` lines. Which of the two would you put in front of an on-call analyst, and what
would you change first?

---

## Part 5 — Answer as the defender (15 min)

You are the on-call engineer. It is 03:00 UTC and you have the log in Part 4.

1. **Which principal is compromised?** (one line, with the evidence that decides it)
2. **What did the intruder read?** Name the namespaces and the Secrets, and say what you
   cannot know from this log.
3. **What did they leave behind?** List the pods, their namespaces, their images.
4. **What is the first containment action that does not break the customers?** Compare your
   answer with what Rackspace did on 18 November 2026: it disabled the administration
   console, which also blocked every customer's ability to rotate the credentials it had
   just told them to rotate. Is that trade the right one at 03:00?
5. **What do you tell customers in the first notice?** Compare with the wording that
   survived in `../sources/01-bc-notification-2026-11-21.md`.

**Discussion prompts** (no answers):

- In this incident nothing was denied. What would a detection programme built on blocked
  requests have contributed?
- The audit log cannot tell you what was inside the Secret. What does that imply about where
  a Kubernetes incident's real blast radius is measured?
- The company's answer, twelve days later, was to end the product. What is the equivalent
  decision for a defender who cannot end theirs?

---

## Exercises and weights (100)

| # | Exercise | Artefact | Weight |
|---|---|---|---|
| 1 | 1.1 — who writes the baseline events | one paragraph | 10 |
| 2 | 2.1 — the cost of `RequestResponse` on secrets | decoded value + paragraph | 15 |
| 3 | 3.1 — the first event of the intrusion, and what the server answered | the query output | 10 |
| 4 | 4.1 — read the triage verdict | one sentence each on two principals | 15 |
| 5 | 4.2 — the easy rule, the run that defeats it, the rewrite | rule + log excerpt + rewrite | 30 |
| 6 | 4.3 — the two Sigma rules compared | short comparison | 10 |
| 7 | Part 5 — the defender's answers | five short answers | 10 |

**Marking notes.** Exercise 5 carries the marks because it is the only one that cannot be
passed by reading: a rule that fires on the IOC prefixes earns half, and the second half is
the rewrite plus the evidence that it catches the renamed run and not `monitor`. An answer
to exercise 2 that says "the log gets bigger" earns nothing; the mark is for naming the
secret itself and the consequence.

---

## Troubleshooting, from the runs this lab was built on

| Symptom | Cause | Fix |
|---|---|---|
| `cannot use public IP 127.0.0.1 with endpoint reconciler` | the default endpoint reconciler refuses a loopback advertise address | `--endpoint-reconciler-type=none`, which `cluster-up.sh` passes |
| `connection to the server ... was refused` after `cluster-up.sh` | the API server exited | `tail apiserver.log`; almost always a flag or a port clash |
| `bind: address already in use` | an earlier lab run is still up | `./cluster-down.sh`, then check `ss -ltn \| grep -E ':(2379\|6443)'` |
| `No resources found` for `kubectl get nodes` | there is no kubelet to register one | expected: the *list* still lands in the audit log, which is what the lab reads |
| pods never leave `Pending` | no scheduler | expected |
| the audit log is empty | the API server was started without `--audit-log-path`, or by a different user than the one reading the file | check `apiserver.log` for the flags it received |
| `triage_k8s_audit.py --selftest` fails on a fresh checkout | the two sample logs are missing or were edited | `git status`; the assertion names the file it could not read |
