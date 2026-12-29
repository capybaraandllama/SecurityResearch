#!/usr/bin/env python3
"""Triage an nginx-style access log for React2Shell exploitation.

The exploit is one POST to a Server Function endpoint. Nothing in the URL tells
you it is an attack, so this script expects a log_format that appends the
Next-Action header (the exploit sends any value; a legitimate server-action post
sends the action id it was given):

    log_format rsc '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" "$http_user_agent" '
                    'next_action=$http_next_action';

Scoring, in the shape used by the other labs:

    3  server-action POST + Next-Action present + 500 + tiny response body
       (the Flight decoder throws; the exploit reads the digest out of the error)
    2  server-action POST + Next-Action present + 4xx
    1  scanner user-agent on a server-action path
    flag at >= 3; anything else is printed as context, not as a verdict

Usage: python3 triage_react2shell.py sample-access.log [--json]
Exit codes: 0 = nothing flagged, 1 = at least one flagged line, 2 = bad input.
"""

import json
import re
import sys

# Paths attackers were observed using, widest first (defusedcyber honeypot data).
SERVER_ACTION_PATHS = (
    "/", "/_next/server-actions", "/_next/webpack-hmr", "/_next/flight",
    "/_next/refresh", "/_next/redirect", "/_next/turbopack/flight",
    "/_react/flight", "/_next/data/",
)

SCANNER_UA = ("assetnote", "go-http-client", "python-requests", "aiohttp",
              "nuclei", "zgrab", "masscan")

# The fileless variant hooks http.Server.prototype.emit and answers on a path the
# application does not serve. A request for it is post-exploitation, not a probe.
BACKDOOR_PATHS = ("/favicon.login.ico",)

LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<bytes>\d+|-) '
    r'"(?P<referer>[^"]*)" "(?P<ua>[^"]*)"'
    r'(?: next_action=(?P<next_action>\S*))?'
)


def is_server_action_path(path: str) -> bool:
    return path.startswith("/_next/data/") or path in SERVER_ACTION_PATHS


def score(rec: dict) -> tuple[int, list[str]]:
    why = []
    pts = 0
    sa = rec["method"] == "POST" and is_server_action_path(rec["path"])
    has_action = bool(rec.get("next_action"))
    small_body = rec["bytes"].isdigit() and int(rec["bytes"]) < 1024

    if sa and has_action and rec["status"] == "500" and small_body:
        pts += 3
        why.append("server-action POST with Next-Action answered 500 and a tiny body")
    elif sa and has_action and rec["status"].startswith("4"):
        pts += 1
        why.append("server-action POST with Next-Action rejected 4xx (probe)")

    ua = (rec.get("ua") or "").lower()
    if rec["path"].startswith(BACKDOOR_PATHS):
        pts = max(pts, 3)
        why.append("request for the fileless backdoor's magic path")
    if any(s in ua for s in SCANNER_UA) and (sa or rec["path"].startswith("/_next/")):
        pts += 1
        why.append("scanner user-agent on an RSC endpoint")
    return pts, why


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    if not args:
        print(__doc__)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            lines = [l for l in fh.read().splitlines()
                     if l.strip() and not l.lstrip().startswith("#")]
    except OSError as exc:
        print(f"cannot read {args[0]}: {exc}", file=sys.stderr)
        return 2

    results, flagged = [], 0
    for line in lines:
        m = LINE.match(line)
        if not m:
            results.append({"line": line, "score": 0, "why": ["unparsed"], "flag": False})
            continue
        rec = m.groupdict()
        pts, why = score(rec)
        flag = pts >= 3
        flagged += flag
        results.append({
            "ip": rec["ip"], "time": rec["time"], "method": rec["method"],
            "path": rec["path"], "status": rec["status"], "bytes": rec["bytes"],
            "ua": rec["ua"], "next_action": rec.get("next_action") or "",
            "score": pts, "why": why, "flag": flag,
        })

    if as_json:
        print(json.dumps({"flagged": flagged, "total": len(results), "results": results}, indent=2))
    else:
        print(f"{'SCORE':<6}{'FLAG':<6}{'STATUS':<8}{'BYTES':<7}{'METHOD':<8}PATH  (ip / ua)")
        for r in results:
            if "method" not in r:
                print(f"{'-':<6}{'-':<6}{'-':<8}{'-':<7}{'-':<8}unparsed: {r['line'][:70]}")
                continue
            print(f"{r['score']:<6}{'YES' if r['flag'] else '':<6}{r['status']:<8}"
                  f"{r['bytes']:<7}{r['method']:<8}{r['path']}  "
                  f"({r['ip']} / {r['ua'][:28]})")
            for w in r["why"]:
                print(f"      - {w}")
        print(f"\n{flagged} of {len(results)} lines flagged")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
