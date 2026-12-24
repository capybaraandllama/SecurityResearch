#!/usr/bin/env python3
r"""
nemesiis_honeypot.py - low-interaction IIS/ASP.NET honeypot for NemesIIS
=========================================================================

Listens like a stock IIS 10.0 / ASP.NET 4.0.30319 host and records every
request that looks like NemesIIS (CVE-2026-142748) reconnaissance or
exploitation. Nothing is executed and nothing is written outside the log
file; the "vulnerable" behaviour is faked at the HTTP layer only.

What it captures that IIS logs lose
-----------------------------------
IIS W3C logs truncate long request lines and drop most headers. The check
payload that scanners send is a single ~250-character path segment, and
the token they expect echoed back travels in a request header. Both are
logged here in full, plus a decoded copy of the injected VB.

Responses
---------
  /                    a plausible "IIS Windows Server" welcome page
  exploit-shaped GET   200 with the marker string the scanner expects
                       (NEMESIIS-RCE:<their token>:<fake hostname>) so the
                       scanner records a "vulnerable" host and comes back
  anything else        404 in IIS error-page style

Run it on a throwaway VPS or an isolated VM segment - never on a host
that holds anything you care about. It is intentionally single-purpose:
it is a tripwire and a sensor, not a general web server.

Usage
-----
  python3 nemesiis_honeypot.py --port 80 --log /var/log/nemesiis.jsonl
  python3 nemesiis_honeypot.py --port 8443 --tls-cert cert.pem --tls-key key.pem

Log lines are JSON, one per request, flushed immediately.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

VERSION = "1.0"
MAX_BODY = 8192
PER_IP_PER_MIN = 120          # keep a noisy scanner from filling the disk

IIS_BANNER = "Microsoft-IIS/10.0"
ASPNET_VERSION = "4.0.30319"

WELCOME = b"""<!DOCTYPE html><html><head><title>IIS Windows Server</title>
<style>body{font-family:Segoe UI,Arial,sans-serif;margin:40px}hr{border:0;
border-top:1px solid #ccc}</style></head><body><h1>IIS Windows Server</h1>
<hr><p>This is a default page for the web server. The web server is running
and accepting connections.</p></body></html>"""

ERROR_404 = b"""<!DOCTYPE html><html><head><title>404 - File or directory not found.</title>
</head><body><h1>HTTP Error 404.0 - Not Found</h1>
<h2>The resource you are looking for has been removed, had its name changed,
or is temporarily unavailable.</h2></body></html>"""

# Markers that show up in the path of NemesIIS probes. Ordered so the
# narrowest (a real injection) is reported first.
INDICATORS = [
    ("unicode_quote_u201d", re.compile(r"%E2%80%9[DCF]|[\u201c\u201d\uff02]")),
    ("line_separator_u2028", re.compile(r"%E2%80%A8|[\u2028\u2029]")),
    ("cookieless_token", re.compile(r"\(X\(|%28X%28")),
    ("winsxs_page", re.compile(r"WinSxS[^?]*aspnet_webadmin", re.I)),
    ("triple_dot_traversal", re.compile(r"/\.\.\.(/|%2F)")),
    ("backslash_traversal", re.compile(r"\\\.\.|%5C\.\.")),
    ("vbc_pragma_breakout", re.compile(r"ExternalSource|Shared%20Sub%20New|Shared\s+Sub\s+New")),
    ("stale_query_trick", re.compile(r"/\.\.\?")),
]

# What a successful check looks like from the attacker's side: injected VB
# writes NEMESIIS-RCE: + a token from a request header + the host name.
RCE_RE = re.compile(r"NEMESIIS[-_]RCE:%?|NEMESIIS-LAB:")
HDR_RE = re.compile(r"Headers\((?:%E2%80%9C|\u201c)([A-Za-z0-9_-]{1,32})")


class Recorder:
    def __init__(self, path: str):
        self.path = path
        self.lock = threading.Lock()
        self.recent: dict[str, list[float]] = {}
        if path:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    def allow(self, ip: str) -> bool:
        now = time.time()
        with self.lock:
            hits = [t for t in self.recent.get(ip, []) if now - t < 60]
            if len(hits) >= PER_IP_PER_MIN:
                return False
            hits.append(now)
            self.recent[ip] = hits
            return True

    def write(self, record: dict) -> None:
        line = json.dumps(record, ensure_ascii=False)
        with self.lock:
            if self.path:
                with open(self.path, "a", encoding="utf-8") as fh:
                    fh.write(line + "\n")
            else:
                print(line, flush=True)

    def prune(self) -> None:
        cutoff = time.time() - 300
        with self.lock:
            for ip in [k for k, v in self.recent.items() if not v or v[-1] < cutoff]:
                self.recent.pop(ip, None)


class Handler(BaseHTTPRequestHandler):
    server_version = "Microsoft-IIS/10.0"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # --- helpers ---------------------------------------------------------
    def log_message(self, *_args):        # silence the default stderr spam
        pass

    def classify(self, raw_path: str) -> tuple[list[str], str]:
        decoded = unquote(raw_path, errors="replace")
        seen = [name for name, rx in INDICATORS if rx.search(raw_path) or rx.search(decoded)]
        if "vbc_pragma_breakout" in seen or "winsxs_page" in seen:
            verdict = "exploit"
        elif seen:
            verdict = "probe"
        elif raw_path == "/" or raw_path.startswith("/favicon"):
            verdict = "benign"
        else:
            verdict = "scan"
        return seen, verdict

    def fake_marker(self, decoded_path: str, headers) -> bytes:
        """Return the exact marker string a vulnerable host would emit,
        without ever executing anything."""
        token = ""
        m = HDR_RE.search(decoded_path)
        if m:
            token = headers.get(m.group(1).lower(), "")
        if not token:
            # Scanners compare the token they injected with the one that comes
            # back; an empty field looks wrong, so mint a plausible one.
            token = __import__("os").urandom(4).hex()
        host = getattr(self.server, "fake_hostname", "WEB01")
        prefix = "NEMESIIS-LAB" if "NEMESIIS-LAB" in decoded_path else "NEMESIIS-RCE"
        return f"{prefix}:{token}:{host}".encode()

    def record(self, verdict: str, indicators: list[str], body: bytes) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            body = body[:MAX_BODY]
        rec = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "src": self.client_address[0],
            "src_port": self.client_address[1],
            "method": self.command,
            "request_line": self.requestline,
            "path_raw": self.path[:4000],
            "path_decoded": unquote(self.path, errors="replace")[:4000],
            "http": self.request_version,
            "headers": dict(self.headers.items()),
            "body_b64": __import__("base64").b64encode(body).decode() if body else "",
            "indicators": indicators,
            "verdict": verdict,
            "user_agent": self.headers.get("User-Agent", ""),
        }
        self.server.recorder.write(rec)

    # --- request handling ------------------------------------------------
    def handle_one(self):
        if not self.server.recorder.allow(self.client_address[0]):
            self.close_connection = True
            return
        body = b""
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            body = self.rfile.read(min(length, MAX_BODY))

        raw_path = self.path
        indicators, verdict = self.classify(raw_path)
        self.record(verdict, indicators, body)
        self.server.stats[verdict] = self.server.stats.get(verdict, 0) + 1

        if verdict in ("exploit", "probe"):
            payload = self.fake_marker(unquote(raw_path, errors="replace"), self.headers)
            self.reply(200, payload, extra_headers={
                "Cache-Control": "private",
                "X-AspNet-Version": ASPNET_VERSION,
            })
        elif unquote(raw_path) in ("/", "/iisstart.htm", "/iisstart.png"):
            self.reply(200, WELCOME, ctype="text/html; charset=utf-8")
        else:
            self.reply(404, ERROR_404, ctype="text/html; charset=utf-8")

    def reply(self, code: int, body: bytes, ctype="text/plain; charset=utf-8", extra_headers=None):
        self.send_response_only(code)   # send_response() would add its own Server/Date
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Server", IIS_BANNER)
        self.send_header("X-Powered-By", "ASP.NET")
        self.send_header("Date", self.date_time_string())
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)
        self.close_connection = True

    do_GET = do_POST = do_HEAD = do_PUT = do_OPTIONS = do_DELETE = do_PATCH = handle_one


def main() -> int:
    ap = argparse.ArgumentParser(description="NemesIIS honeypot (sensor, not a server)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--log", default="nemesiis-honeypot.jsonl",
                    help="JSONL log path, or '-' for stdout")
    ap.add_argument("--hostname", default="WEB01", help="fake NetBIOS name to echo")
    ap.add_argument("--tls-cert")
    ap.add_argument("--tls-key")
    args = ap.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True
    httpd.recorder = Recorder("" if args.log == "-" else args.log)
    httpd.stats = {}
    httpd.fake_hostname = args.hostname

    if args.tls_cert and args.tls_key:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(args.tls_cert, args.tls_key)
        httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)

    scheme = "https" if args.tls_cert else "http"
    print(f"NemesIIS honeypot v{VERSION} on {scheme}://{args.host}:{args.port} "
          f"(log: {args.log})", file=sys.stderr)
    print("isolated hosts only - the marker is faked, nothing is executed", file=sys.stderr)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print(f"\nstopped: {httpd.stats}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
