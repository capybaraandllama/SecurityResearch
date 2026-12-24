#!/usr/bin/env python3
"""
triage_iis_logs.py - find NemesIIS (CVE-2026-142748) activity in IIS logs
=========================================================================

Reads W3C-format IIS logs (the default `C:\\inetpub\\logs\\LogFiles\\W3SVC*`)
and scores every request against the request shapes published for
NemesIIS. Writes a human summary and, optionally, JSON.

    python3 triage_iis_logs.py u_ex261209.log
    python3 triage_iis_logs.py --json out.json /var/log/iis/*.log
    zcat u_ex261209.log.gz | python3 triage_iis_logs.py -

Why a scorer and not a regex: individual tokens occur in benign traffic
(`(X(` shows up in odd user agents, `...` in broken links). The publish-
ed check has a very specific combination - cookieless prefix, a >259
character segment, an encoded curly quote or U+2028, and a traversal to a
page under WinSxS - so require at least two independent families before
calling something an exploit attempt.

Note on fidelity: IIS truncates cs-uri-stem at 4096 bytes and does not log
headers, so the *token* a scanner expects back (sent in a header) is not in
the log. Correlate with the honeypot sensor or HTTP.sys logs if you need it.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import re
import sys
from collections import Counter, defaultdict

# family -> (weight, compiled pattern)
RULES = [
    ("unicode_quote",   3, re.compile(r"%E2%80%9[DCF]|%EF%BC%82", re.I)),
    ("line_separator",  3, re.compile(r"%E2%80%A8|%E2%80%A9", re.I)),
    ("cookieless",      2, re.compile(r"\(X\(|%28X%28", re.I)),
    ("triple_dot",      2, re.compile(r"/\.\.\.(/|%2f)", re.I)),
    ("backslash_dotdot", 2, re.compile(r"\\\.\.|%5c\.\.", re.I)),
    ("winsxs_page",     4, re.compile(r"winsxs[^?]*aspnet_webadmin", re.I)),
    ("pragma_breakout", 4, re.compile(r"externalsource|shared\+?sub\+?new|shared%20sub", re.I)),
    ("stale_query",     2, re.compile(r"/\.\.\?" )),
    ("vb_payload",      3, re.compile(r"httpcontext|environment\.machinename|net\.webclient", re.I)),
]

VERDICT = ((10, "exploit-attempt"), (6, "probe"), (2, "suspicious"))


def raw_lines(path: str):
    """Yield raw byte lines.

    Do NOT use text-mode iterators here: a NemesIIS payload contains U+2028,
    which Python (and many log shippers) treat as a line break. Text mode
    silently shreds the record into several "lines" and every field after
    cs-uri-stem shifts. Read bytes, split on CRLF/LF only, decode afterwards.
    """
    if path == "-":
        data = sys.stdin.buffer.read()
    elif path.endswith(".gz"):
        with gzip.open(path, "rb") as fh:
            data = fh.read()
    else:
        with open(path, "rb") as fh:
            data = fh.read()
    for line in data.split(b"\n"):
        yield line.rstrip(b"\r")


DEFAULT_FIELDS = ["date", "time", "s-ip", "cs-method", "cs-uri-stem", "cs-uri-query",
                  "s-port", "cs-username", "c-ip", "cs(User-Agent)", "sc-status",
                  "sc-substatus", "sc-win32-status", "time-taken"]


def parse(path: str):
    fields = list(DEFAULT_FIELDS)
    for raw in raw_lines(path):
        if not raw:
            continue
        line = raw.decode("utf-8", "replace")
        if line.startswith("#Fields:"):
            fields = line[len("#Fields:"):].strip().split(" ")
            continue
        if line.startswith("#"):
            continue
        # IIS separates fields with single spaces; a payload may contain
        # spaces, in which case the record is genuinely ambiguous and the
        # extra tokens belong to cs-uri-stem. Re-join the overflow so the
        # rest of the row stays aligned.
        parts = line.split(" ")
        if len(parts) < len(fields):
            continue
        if len(parts) > len(fields):
            extra = len(parts) - len(fields)
            parts = parts[:4] + [" ".join(parts[4:4 + extra + 1])] + parts[5 + extra:]
        yield dict(zip(fields, parts))


def score(row: dict):
    uri = (row.get("cs-uri-stem", "") or "") + "?" + (row.get("cs-uri-query", "") or "")
    ua = row.get("cs(User-Agent)", "") or ""
    hits, total = [], 0
    for name, weight, rx in RULES:
        if rx.search(uri) or rx.search(ua):
            hits.append(name)
            total += weight
    # A >259-char stem is what disables ASP.NET's strict path check.
    if len(row.get("cs-uri-stem", "")) > 400:
        hits.append("long_path")
        total += 2
    verdict = "clean"
    for threshold, label in VERDICT:
        if total >= threshold:
            verdict = label
            break
    if verdict == "clean" and hits:
        verdict = "suspicious"
    return total, hits, verdict, uri


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--json", help="write findings as JSON")
    ap.add_argument("--min", default="suspicious",
                    choices=["suspicious", "probe", "exploit-attempt"],
                    help="lowest verdict to report")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    order = {"clean": 0, "suspicious": 1, "probe": 2, "exploit-attempt": 3}
    floor = order[args.min]

    findings, per_ip, families = [], Counter(), Counter()
    total_rows = 0

    for log in args.logs:
        for row in parse(log):
            total_rows += 1
            total, hits, verdict, uri = score(row)
            if order[verdict] < floor:
                continue
            ip = row.get("c-ip", "?")
            per_ip[ip] += 1
            families.update(hits)
            findings.append({
                "log": log,
                "ts": f'{row.get("date","?")}T{row.get("time","?")}',
                "src": ip,
                "method": row.get("cs-method"),
                "status": row.get("sc-status"),
                "time_taken_ms": row.get("time-taken"),
                "score": total,
                "verdict": verdict,
                "indicators": hits,
                "uri": uri[:2000].replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"),
                "ua": row.get("cs(User-Agent)", "")[:200],
            })

    findings.sort(key=lambda f: (-f["score"], f["ts"]))
    print(f"parsed {total_rows} requests, {len(findings)} at or above '{args.min}'")
    print()
    if findings:
        print(f"{'timestamp':20} {'source':16} {'status':>6} {'score':>5}  verdict / indicators")
        for f in findings[:args.top]:
            print(f"{f['ts']:20} {f['src']:16} {f['status']:>6} {f['score']:>5}  "
                  f"{f['verdict']}: {','.join(f['indicators'])}")
        print()
        print("top sources:")
        for ip, n in per_ip.most_common(5):
            print(f"  {ip:16} {n}")
        print("indicator families:")
        for name, n in families.most_common():
            print(f"  {name:18} {n}")
        print(f"\nfirst payload path:\n  {findings[0]['uri'][:400]}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"parsed": total_rows, "findings": findings}, fh, indent=2)
        print(f"\njson written to {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
