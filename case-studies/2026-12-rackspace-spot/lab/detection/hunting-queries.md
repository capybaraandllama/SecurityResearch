# Hunting queries against the audit log

Every command here runs against the bundled `sample-audit.log` and was run before it was
written down. `jq` is the shortest way to ask each question; a Python equivalent follows for
readers who do not have it.

```bash
cd lab/detection
```

---

## 1. Who read a Secret, and when

```bash
jq -r 'select(.objectRef.resource=="secrets" and (.verb=="get" or .verb=="list"))
       | [.requestReceivedTimestamp[11:23], .user.username, .verb,
          (.objectRef.namespace // "-"), (.objectRef.name // "(all)")] | @tsv' sample-audit.log
```

```
21:52:55.227	monitor   list	web	(all)
21:52:55.259	monitor   get 	web	db-credentials
21:53:00.374	spot-ops  list	web	(all)
21:53:00.407	spot-ops  list	payments	(all)
21:53:00.442	spot-ops  get 	web	stripe-api-key
```

Read the result carefully: **two** principals read Secrets. The rule is not "a Secret was
read" — it is "a principal that does not usually read Secrets did, across namespaces, in a
burst". The `monitor` lines are the reason the exercise is honest.

## 2. What workloads appeared, and what did they run

```bash
jq -r 'select(.verb=="create" and .objectRef.resource=="pods")
       | [.requestReceivedTimestamp[11:23], .user.username, .objectRef.namespace,
          .objectRef.name, (.requestObject.spec.containers[0].image // "not logged")] | @tsv' sample-audit.log
```

```
21:52:59.136	admin     web      web-api-7f9c-x2m         nginx:1.27
21:52:59.170	admin     web      web-api-7f9c-b7q         nginx:1.27
21:52:59.201	admin     payments payments-worker-5d8-pk4   nginx:1.27
21:53:00.276	spot-ops  web      i1-enum-0                alpine:3.20
21:53:00.310	spot-ops  web      glm-collect-1            alpine:3.20
21:53:00.343	spot-ops  payments probe-2                 alpine:3.20
```

The image column is only there because the audit policy records pod creation at
`RequestResponse`. At `Metadata` this query cannot be asked at all — that is the point of
`audit-policy.yaml`'s second rule.

## 3. Who sized the estate

```bash
jq -r 'select(.verb=="list" and (.objectRef.resource=="nodes"
        or .objectRef.resource=="persistentvolumes"
        or .objectRef.resource=="persistentvolumeclaims"))
       | [.user.username, .objectRef.resource] | @tsv' sample-audit.log
```

```
spot-ops	nodes
spot-ops	persistentvolumeclaims
spot-ops	persistentvolumes
```

A tenant's application code never lists nodes. An operator does, daily, and so does a
cluster autoscaler — which is why this query needs the principal column beside it.

## 4. Everything one principal did, in order

```bash
jq -r 'select(.user.username=="spot-ops")
       | [.requestReceivedTimestamp[11:23], .verb, .objectRef.resource,
          (.objectRef.namespace // "-"), (.objectRef.name // "")] | @tsv' sample-audit.log
```

This is the intrusion, reconstructed from the log alone, in the order it happened. Compare
it with `timeline.csv`, which was built from public reporting: the log has second-level
detail the outside world never saw.

## 5. What was refused

```bash
jq -r 'select(.responseStatus.code >= 300)
       | [.requestReceivedTimestamp[11:23], .user.username, .verb,
          .objectRef.resource, .responseStatus.code] | @tsv' sample-audit.log | sort | uniq -c | sort -rn | head
```

```
      1 21:52:50.635	admin	get	rolebindings	404
      1 21:52:50.538	admin	get	roles	404
      1 21:52:50.537	admin	get	clusterrolebindings	404
      1 21:52:50.535	admin	get	clusterroles	404
      ...
```

Every failure in the sample is `admin` discovering that a resource does not exist in this
stripped-down control plane — `kubectl apply` probing before it creates. **There are no
403s anywhere in the log**, and that is the incident's shape rather than a gap in the
exercise: the intruder held a credential that was allowed everything it tried. A hunt that
watches for `Forbidden` would have seen nothing on 17 November 2026.

## 6. The same questions in Python

```python
import json
for line in open("sample-audit.log"):
    e = json.loads(line)
    ref = e.get("objectRef") or {}
    if ref.get("resource") == "secrets" and e.get("verb") in ("get", "list"):
        print(e["requestReceivedTimestamp"][11:23], e["user"]["username"],
              e["verb"], ref.get("namespace"), ref.get("name") or "(all)")
```

`triage_k8s_audit.py` in this directory is the grown-up version of that snippet: it groups
by principal, scores the behaviour, and prints the verdict with the evidence in order.

## What these queries cannot see

- **A cluster with no audit policy.** Without `--audit-policy-file` and
  `--audit-log-path` the API server writes nothing, and every query above returns an empty
  result that looks like a quiet day. Check that the file has events in it before you
  believe a negative.
- **Anything the policy drops.** A request that never reached the API server — direct
  kubelet access, a stolen kubeconfig used against a control plane that logs at `None`,
  etcd read directly — leaves no line here.
- **The contents of a Secret.** By design: `Metadata` on `secrets` records who read what,
  not what they read. If that distinction matters to your incident, the credential you are
  worried about was in a *different* system's log, and this one only tells you who touched
  it.
