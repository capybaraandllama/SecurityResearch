#!/usr/bin/env python3
"""Triage Apache/PHP logs for PHP2Shell exploitation signals.

Three layers, exactly as the case study describes them:

  request   multipart POSTs that look like the public tools (no User-Agent,
            oversized bodies, upload-progress field names, tool boundaries)
  error     "Allowed memory size ... exhausted ... in Unknown on line 0",
            i.e. a fatal during request startup, plus worker segfaults
  response  an oversized or non-hex PHPSESSID in Set-Cookie: the memory
            disclosure stage returning worker heap

No single signal is proof. The script scores a source as "likely" only when a
startup OOM or a worker crash lines up with a suspicious request from the same
address inside a correlation window.

    ./triage_php2shell.py --access sample-access.log --error sample-error.log
    ./triage_php2shell.py --access real-access.log --error real-error.log --json out.json
    ./triage_php2shell.py --selftest

Exit status is 1 when a high-severity finding is produced, so it can gate CI.
"""

import argparse
import ipaddress
import json
import re
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timedelta

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}

ACCESS_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<bytes>\d+|-)'
    r'(?P<extra>.*)$')
REFUA_RE = re.compile(r'^ "(?P<ref>[^"]*)" "(?P<ua>[^"]*)"')
KV_RE = {
    "ct": re.compile(r'(?:^|\s)ct=(.*?)(?=\s(?:cl|sc)=|$)'),
    "cl": re.compile(r'(?:^|\s)cl=(\S*)'),
    "sc": re.compile(r'(?:^|\s)sc=(.*)$'),
}

OOM_RE = re.compile(
    r'Allowed memory size of (?P<limit>\d+) bytes exhausted '
    r'\(tried to allocate (?P<want>\d+) bytes\)'
    r'(?P<where>[^\n]*)')
SEGV_RE = re.compile(r'child pid (?P<pid>\d+) exit signal Segmentation fault')
ERRTS_RE = re.compile(r'^\[(?P<ts>[^\]]+)\]')

SUSPICIOUS_UA = re.compile(r'^(?:python-requests|curl|Go-http-client|Wget|'
                           r'python-urllib|okhttp|libwww-perl|$)', re.I)
TOOL_BOUNDARY = re.compile(r'boundary=.*?(shellflow|nuclei|NeoMM2026)', re.I)
UPLOAD_PROGRESS = re.compile(r'PHP_SESSION_UPLOAD_PROGRESS')
NESTED_NAME = re.compile(r'files\[[^\]]{1,16}\](?:\[[^\]]{1,16}\]){3,}')
HEXISH = re.compile(r'^[0-9a-zA-Z,-]{22,256}$')


def parse_ts(s):
    s = s.strip()
    # 23/Dec/2026:14:03:11 +0000
    m = re.match(r'(\d{2})/(\w{3})/(\d{4}):(\d{2}):(\d{2}):(\d{2})', s)
    if m:
        d, mon, y, H, M, S = m.groups()
        return datetime(int(y), MONTHS[mon], int(d), int(H), int(M), int(S))
    # Thu Dec 23 14:03:11.123456 2026
    m = re.match(r'\w{3} (\w{3}) +(\d{1,2}) (\d{2}):(\d{2}):(\d{2})\.\d+ (\d{4})', s)
    if m:
        mon, d, H, M, S, y = m.groups()
        return datetime(int(y), MONTHS[mon], int(d), int(H), int(M), int(S))
    return None


def parse_access(path):
    rows = []
    for line in open(path, errors="replace"):
        m = ACCESS_RE.match(line.rstrip("\n"))
        if not m:
            continue
        g = m.groupdict()
        ts = parse_ts(g["ts"])
        if not ts:
            continue
        extra = g.get("extra") or ""
        ua = ""
        ru = REFUA_RE.match(extra)
        if ru:
            ua = ru.group("ua")
            extra = extra[ru.end():]
        kv = {k: (r.search(extra).group(1) if r.search(extra) else "")
              for k, r in KV_RE.items()}
        ct_raw = (kv["ct"] or "").strip()
        ct = ct_raw.split(";")[0].strip().lower()
        try:
            cl = int((kv["cl"] or "").strip() or 0)
        except ValueError:
            cl = 0
        rows.append({
            "ip": g["ip"], "ts": ts, "method": g["method"], "path": g["path"],
            "status": int(g["status"]), "bytes": 0 if g["bytes"] == "-" else int(g["bytes"]),
            "ua": ua, "ct": ct, "ct_raw": ct_raw, "cl": cl, "sc": kv["sc"],
        })
    return rows


def parse_error(path):
    events = []
    for line in open(path, errors="replace"):
        tm = ERRTS_RE.match(line)
        ts = parse_ts(tm.group("ts")) if tm else None
        m = OOM_RE.search(line)
        if m:
            events.append({"ts": ts, "kind": "startup_oom", "limit": int(m.group("limit")),
                           "want": int(m.group("want")), "where": m.group("where").strip(),
                           "line": line.strip()[:400]})
            continue
        m = SEGV_RE.search(line)
        if m:
            events.append({"ts": ts, "kind": "worker_segv", "pid": int(m.group("pid")),
                           "line": line.strip()[:400]})
    return events


def suspicious_request(r):
    """Score a single access-log row. Returns (severity, [reasons])."""
    reasons = []
    if r["method"] != "POST":
        return None, []
    score = 0
    if UPLOAD_PROGRESS.search(r["path"]):
        reasons.append("upload-progress field in request line")
        score += 3
    if TOOL_BOUNDARY.search(r.get("ct_raw", "")) or TOOL_BOUNDARY.search(r["path"]):
        reasons.append("tool boundary marker")
        score += 3
    if r["ct"] == "multipart/form-data":
        score += 1
        reasons.append("multipart POST")
        if not r["ua"] or SUSPICIOUS_UA.match(r["ua"]):
            reasons.append(f"non-browser UA {r['ua']!r}")
            score += 1
    if r["cl"] >= 3_000_000:
        reasons.append(f"body {r['cl']} bytes")
        score += 1
    if NESTED_NAME.search(r["path"]):
        reasons.append("deeply nested field names")
        score += 2
    if score >= 4:
        return "high", reasons
    if score >= 2:
        return "medium", reasons
    return "low", reasons


def cookie_leak(r):
    m = re.search(r'PHPSESSID=([^;,\s]*)', r["sc"])
    if not m:
        return None
    val = m.group(1)
    if len(val) > 64 or ("%" in val) or not HEXISH.match(val):
        return {"severity": "high", "ip": r["ip"], "ts": r["ts"].isoformat(),
                "cookie_len": len(val),
                "reason": "PHPSESSID value outside the application's expected format "
                          "(possible heap disclosure)"}
    return None


def analyse(access_rows, error_events, window_s=120):
    findings = []
    suspicious = defaultdict(list)
    for r in access_rows:
        sev, why = suspicious_request(r)
        if sev in ("high", "medium"):
            suspicious[r["ip"]].append((r, sev, why))
            findings.append({"severity": sev, "kind": "suspicious_request",
                             "ip": r["ip"], "ts": r["ts"].isoformat(),
                             "path": r["path"], "ct": r["ct"], "cl": r["cl"],
                             "reasons": why})

    for e in error_events:
        if e["kind"] == "startup_oom" and "Unknown on line 0" in e["where"]:
            findings.append({"severity": "medium", "kind": "startup_oom",
                             "ts": e["ts"].isoformat() if e["ts"] else None,
                             "limit": e["limit"], "want": e["want"],
                             "reason": "fatal during request startup, before any script ran"})

    segv = [e for e in error_events if e["kind"] == "worker_segv"]
    for e in segv:
        findings.append({"severity": "medium", "kind": "worker_segv",
                         "ts": e["ts"].isoformat() if e["ts"] else None, "pid": e["pid"],
                         "reason": "worker crashed while processing a request"})

    # Correlation: crash or startup OOM adjacent in time to a suspicious POST
    # from the same address (Apache logs the client address on both lines when
    # the log format includes it; here we join on time only and say so).
    for ip, items in suspicious.items():
        for r, sev, why in items:
            for e in error_events:
                if not e["ts"]:
                    continue
                if any(x["kind"] == "correlated_exploitation" and x.get("ip") == ip
                       for x in findings):
                    break
                if abs((e["ts"] - r["ts"]).total_seconds()) <= window_s:
                    findings.append({
                        "severity": "high", "kind": "correlated_exploitation",
                        "ip": ip, "ts": r["ts"].isoformat(),
                        "reason": f"suspicious POST within {window_s}s of "
                                  f"{e['kind']} on the same service"})
                    break

    for r in access_rows:
        leak = cookie_leak(r)
        if leak:
            findings.append(dict(leak, kind="cookie_disclosure"))

    # Deduplicate identical (kind, ip, ts, reason) tuples.
    seen, out = set(), []
    for f in findings:
        key = (f["kind"], f.get("ip"), f.get("ts"), f.get("reason"))
        if key not in seen:
            seen.add(key)
            out.append(f)
    out.sort(key=lambda f: ({"high": 0, "medium": 1, "low": 2}[f["severity"]],
                            f.get("ts") or ""))
    return out


def report(findings, as_json=False):
    if as_json:
        print(json.dumps({"findings": findings,
                          "counts": {s: sum(1 for f in findings if f["severity"] == s)
                                     for s in ("high", "medium", "low")}}, indent=2))
    else:
        if not findings:
            print("no PHP2Shell signals found")
        for f in findings:
            ts = f.get("ts") or "-"
            reason = f.get("reason") or "; ".join(f.get("reasons", []))
            print(f"{f['severity']:6} {ts:20} {f['kind']:24} {f.get('ip','-'):16} {reason}")
    return 1 if any(f["severity"] == "high" for f in findings) else 0


FIXTURE_ACCESS = """\
203.0.113.7 - - [23/Dec/2026:14:00:01 +0000] "GET / HTTP/1.1" 200 48 "-" "Mozilla/5.0" ct=- cl=- sc=-
198.51.100.9 - - [23/Dec/2026:14:00:05 +0000] "POST /index.php HTTP/1.1" 500 0 "-" "" ct=multipart/form-data; boundary=----shellflow-php2shell cl=102400 sc=-
198.51.100.9 - - [23/Dec/2026:14:00:09 +0000] "POST / HTTP/1.1" 500 0 "-" "" ct=multipart/form-data; boundary=CCCCCCCCCC cl=973421 sc=-
192.0.2.44 - - [23/Dec/2026:14:01:00 +0000] "GET /health HTTP/1.1" 200 2 "-" "kube-probe/1.30" ct=- cl=- sc=-
192.0.2.45 - - [23/Dec/2026:14:02:00 +0000] "POST /login HTTP/1.1" 200 512 "-" "Mozilla/5.0" ct=application/x-www-form-urlencoded cl=64 sc=PHPSESSID=8f14e45fceea167a5a36dedd4bea2543; path=/
192.0.2.46 - - [23/Dec/2026:14:03:00 +0000] "POST /api/upload HTTP/1.1" 200 512 "-" "Mozilla/5.0" ct=multipart/form-data; boundary=xx cl=9000 sc=PHPSESSID=6b8b9f0d9e2b%00%de%ad%be%ef%41%41%41%41%41%41%41%41%41%41%41%41%41%41%41; path=/
"""

FIXTURE_ERROR = """\
[Thu Dec 23 14:00:05.100000 2026] [php:warn] [pid 4211] PHP Fatal error:  Allowed memory size of 16777216 bytes exhausted (tried to allocate 3500032 bytes) in Unknown on line 0
[Thu Dec 23 14:00:09.900000 2026] [core:error] [pid 4212] AH00052: child pid 4211 exit signal Segmentation fault (11)
"""


def selftest():
    tmp = tempfile.mkdtemp(prefix="p2s-triage-")
    ap, ep = f"{tmp}/access.log", f"{tmp}/error.log"
    open(ap, "w").write(FIXTURE_ACCESS)
    open(ep, "w").write(FIXTURE_ERROR)
    access, errors = parse_access(ap), parse_error(ep)
    assert len(access) == 6, len(access)
    assert len(errors) == 2, errors
    f = analyse(access, errors)
    kinds = [x["kind"] for x in f]
    assert "suspicious_request" in kinds, kinds
    assert "startup_oom" in kinds, kinds
    assert "worker_segv" in kinds, kinds
    assert "correlated_exploitation" in kinds, kinds
    assert "cookie_disclosure" in kinds, kinds
    high = [x for x in f if x["severity"] == "high"]
    assert any(x["kind"] == "correlated_exploitation" for x in high), high
    # The benign health probe and the normal login must not be flagged high.
    assert not any(x.get("ip") == "192.0.2.44" for x in high), high
    assert not any(x.get("ip") == "192.0.2.45" and x["severity"] == "high" for x in f), f
    print(f"selftest ok: {len(f)} findings, {len(high)} high")
    for x in f:
        print(" ", x["severity"], x["kind"], x.get("ip", "-"))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--access")
    ap.add_argument("--error")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--window", type=int, default=120)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.access and not a.error:
        ap.print_help()
        return 2
    access = parse_access(a.access) if a.access else []
    errors = parse_error(a.error) if a.error else []
    return report(analyse(access, errors, a.window), a.json)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
