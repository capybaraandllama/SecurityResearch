#!/usr/bin/env python3
"""Triage a Kubernetes API-server audit log for the TTPs of the Rackspace Spot breach.

    ./triage_k8s_audit.py sample-audit.log
    ./triage_k8s_audit.py sample-audit.log --json
    ./triage_k8s_audit.py --selftest

The input is the JSON-lines audit log a kube-apiserver writes with
`--audit-log-path ... --audit-log-format=json`. Nothing here needs a cluster.

Why the script models behaviour rather than the published indicators: the incident's
IOCs are a pod-name prefix list (`i1`, `glm-`, `probe`) and an address block, and a
prefix list is exactly what an intruder changes first. The prefix match is reported as
confidence, not as the detection. `--selftest` proves the difference: the synthetic log
in this directory has the same behaviour under different pod names and a different
principal, and the script still ranks that principal first.

Exit codes: 0 clean run, 2 a principal crossed the threshold, 3 the selftest failed.
"""

import argparse
import json
import os
import sys
from collections import defaultdict

# Pod and object name prefixes published by Rackspace in its customer notification.
IOC_PREFIXES = ("i1", "glm-", "probe")

# Cluster-scoped objects an intruder lists to size the estate.
RECON_CLUSTER_OBJECTS = ("nodes", "persistentvolumes", "storageclasses")

# Reads of these objects are the credential harvest.
SECRET_OBJECTS = ("secrets",)

THRESHOLD = 10.0


def load(path):
    events = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                print("  ! line %d is not JSON, skipped" % n, file=sys.stderr)
    return events


def who(event):
    return (event.get("user") or {}).get("username") or "unknown"


def what(event):
    ref = event.get("objectRef") or {}
    return ref.get("resource") or "?"


def where(event):
    ref = event.get("objectRef") or {}
    return ref.get("namespace") or "-"


def name(event):
    ref = event.get("objectRef") or {}
    return ref.get("name") or ""


def when(event):
    """The timestamp to the millisecond, so the evidence lines sort the way they happened."""
    return (event.get("requestReceivedTimestamp") or event.get("stageTimestamp") or "")[:23]


def status(event):
    return (event.get("responseStatus") or {}).get("code")


def is_read(event):
    return event.get("verb") in ("get", "list", "watch")


def image_of(event):
    """The container image from a pod-creation request body, if the policy logged it."""
    obj = event.get("requestObject") or {}
    try:
        return obj["spec"]["containers"][0]["image"]
    except (KeyError, IndexError, TypeError):
        return ""


def ioc_match(text):
    low = text.lower()
    return [p for p in IOC_PREFIXES if low.startswith(p)]


def analyse(events, include_system=False):
    """Return per-principal findings and the ordered evidence lines."""
    findings = defaultdict(lambda: {
        "secret_reads": [],      # (time, namespace, verb, name)
        "pod_creates": [],       # (time, namespace, name, image)
        "recon": [],             # (time, resource)
        "other_writes": [],      # (time, namespace, resource, verb, name)
        "ioc_pods": [],
        "namespaces": set(),
    })

    for e in events:
        user = who(e)
        if not include_system and user.startswith("system:"):
            continue
        if status(e) not in (200, 201, 204, None):
            continue          # a denied or failed call is not an intrusion by itself
        f = findings[user]
        res = what(e)
        if is_read(e) and res in SECRET_OBJECTS:
            f["secret_reads"].append((when(e), where(e), e.get("verb"), name(e)))
            f["namespaces"].add(where(e))
        elif e.get("verb") == "create" and res == "pods":
            pod = name(e)
            f["pod_creates"].append((when(e), where(e), pod, image_of(e)))
            f["namespaces"].add(where(e))
            hit = ioc_match(pod)
            if hit:
                f["ioc_pods"].append((pod, hit))
        elif is_read(e) and res in RECON_CLUSTER_OBJECTS:
            f["recon"].append((when(e), res))
        elif e.get("verb") in ("create", "update", "patch", "delete") and res not in ("pods",):
            f["other_writes"].append((when(e), where(e), res, e.get("verb"), name(e)))

    return findings


def score(f):
    """A deliberately simple model: reads of credentials + workload creation + estate recon."""
    s = 0.0
    s += 3.0 * len(f["secret_reads"])
    s += 2.0 * max(0, len(f["namespaces"]) - 1)
    s += 1.0 * len(f["pod_creates"])
    s += 2.0 * len(f["recon"])
    if f["ioc_pods"]:
        s += 3.0
    return s


def report(path, include_system=False, as_json=False):
    events = load(path)
    findings = analyse(events, include_system)
    ranked = sorted(findings.items(), key=lambda kv: score(kv[1]), reverse=True)

    if as_json:
        out = []
        for user, f in ranked:
            out.append({
                "principal": user,
                "score": score(f),
                "secret_reads": f["secret_reads"],
                "pod_creates": f["pod_creates"],
                "recon": f["recon"],
                "ioc_pod_names": [p for p, _ in f["ioc_pods"]],
            })
        print(json.dumps({"log": path, "events": len(events), "principals": out}, indent=1))
        return 2 if ranked and score(ranked[0][1]) >= THRESHOLD else 0

    print("log: %s" % path)
    print("events: %d" % len(events))
    print()

    print("principals that read Secrets, whether suspicious or not")
    print("  %-28s %-6s %-8s %s" % ("principal", "reads", "ns", "namespaces"))
    for user, f in ranked:
        if f["secret_reads"]:
            ns = sorted(n for n in f["namespaces"] if n != "-")
            print("  %-28s %-6d %-8d %s" % (user, len(f["secret_reads"]), len(ns), ", ".join(ns) or "-"))
    print()

    print("ranked by the model")
    for user, f in ranked:
        s = score(f)
        if s == 0:
            continue
        print("  %-28s score %4.1f   secrets %d   pods %d   recon %d%s"
              % (user, s, len(f["secret_reads"]), len(f["pod_creates"]), len(f["recon"]),
                 "   IOC-named pods: " + ", ".join(p for p, _ in f["ioc_pods"]) if f["ioc_pods"] else ""))
    print()

    suspect, f = ranked[0] if ranked else (None, None)
    if not suspect or score(f) < THRESHOLD:
        print("verdict: nothing crossed the threshold (%.0f)" % THRESHOLD)
        print("        a clean log looks like this; say so rather than guessing")
        return 0

    print("verdict: %s is the principal to investigate" % suspect)
    print()
    print("  the evidence, in the log's own order")
    lines = ([(t, "read", "%s %s in %s" % (verb, name or "(all)", ns))
              for t, ns, verb, name in f["secret_reads"]] +
             [(t, "pod", "%s in %s, image %s" % (pod, ns, img or "not logged"))
              for t, ns, pod, img in f["pod_creates"]] +
             [(t, "recon", "listed %s" % res) for t, res in f["recon"]])
    for t, kind, text in sorted(lines):
        print("  %-19s %-6s %s" % (t, kind, text))
    print()

    # The false positive the exercise is built around.
    others = [(u, len(g["secret_reads"])) for u, g in ranked if u != suspect and g["secret_reads"]]
    if others:
        print("  other principals that read Secrets — compare them against the tenant list")
        for u, n in others:
            print("    %-26s %d read(s)" % (u, n))
        print("  A principal that reads Secrets every day is not the finding; one that")
        print("  appears on the day of the incident, across namespaces, is.")
    return 2


# ---------------------------------------------------------------------------
# selftest: the two bundled logs, with the answer each one should produce
# ---------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))


def selftest():
    checks = []

    def check(label, ok, detail=""):
        checks.append((label, ok, detail))
        print("%-58s %s%s" % (label, "PASS" if ok else "FAIL", "" if ok else "  " + detail))

    real = os.path.join(HERE, "sample-audit.log")
    synth = os.path.join(HERE, "sample-audit-synthetic.log")

    for path, label in ((real, "captured"), (synth, "synthetic")):
        events = load(path)
        findings = analyse(events)
        ranked = sorted(findings.items(), key=lambda kv: score(kv[1]), reverse=True)
        top_user, top = ranked[0]
        check("%s log loads" % label, len(events) > 10, "%d events" % len(events))
        check("%s log: the intruding principal ranks first (%s)" % (label, top_user),
              top_user == "spot-ops" if label == "captured" else top_user == "svc-sync",
              "got %s" % top_user)
        check("%s log: pod creation was seen" % label, len(top["pod_creates"]) >= 3,
              "%d pods" % len(top["pod_creates"]))
        check("%s log: secret reads were seen" % label, len(top["secret_reads"]) >= 3,
              "%d reads" % len(top["secret_reads"]))

    # The captured log carries the published prefixes; the synthetic one must not need them.
    captured = analyse(load(real))
    synthetic = analyse(load(synth))
    check("captured log: IOC-named pods found",
          len(captured["spot-ops"]["ioc_pods"]) == 3,
          str(captured["spot-ops"]["ioc_pods"]))
    check("synthetic log: intruder uses no IOC prefix",
          len(synthetic["svc-sync"]["ioc_pods"]) == 0,
          str(synthetic["svc-sync"]["ioc_pods"]))
    check("synthetic log: still detected without an IOC match",
          score(synthetic["svc-sync"]) >= THRESHOLD,
          "score %.1f" % score(synthetic["svc-sync"]))

    # The false positive: a monitoring principal that reads secrets legitimately.
    for name, label in (("monitor", "captured"), ("prometheus", "synthetic")):
        log = captured if label == "captured" else synthetic
        top_score = max(score(g) for g in log.values())
        check("%s log: %s reads secrets and is not the top principal" % (label, name),
              name in log and score(log[name]) < top_score,
              "score %.1f of a top score of %.1f" % (score(log[name]) if name in log else -1, top_score))

    failed = [c for c in checks if not c[1]]
    print()
    print("%d checks, %d failed" % (len(checks), len(failed)))
    return 3 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("log", nargs="?", help="JSON-lines audit log to triage")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--include-system", action="store_true",
                    help="keep system: principals (the API server's own watchers)")
    ap.add_argument("--selftest", action="store_true", help="run the bundled assertions and exit")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if not args.log:
        ap.error("give a log to triage, or --selftest")
    return report(args.log, args.include_system, args.json)


if __name__ == "__main__":
    sys.exit(main())
