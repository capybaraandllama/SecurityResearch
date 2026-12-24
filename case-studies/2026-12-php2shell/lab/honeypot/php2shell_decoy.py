#!/usr/bin/env python3
"""php2shell decoy: a small PHP-looking web server that records probes.

Purpose: catch scanners that are looking for CVE-2026-109618 / CVE-2026-109619
and give the operator the raw request, classified, without ever running PHP.
It does not exploit anything. It records, classifies, and answers with a page
that looks like a memory-exhausted PHP request, so a scanner that expects the
OOM signature keeps talking.

    ./php2shell_decoy.py --port 8080 --log decoy.jsonl
    ./php2shell_decoy.py --port 8080 --tarpit 3      # slow replies

Classification (recorded per request, no attempt to be complete):
    upload_progress   the PHP_SESSION_UPLOAD_PROGRESS field is present
    nested_names      four or more bracket levels in a field name
    empty_file_part   filename="" present, i.e. the cheap memory-pressure shape
    tool_boundary     a known public-tool multipart boundary
    object_injection  a filename containing a serialized object ("|O:")
    php_in_filename   "<?php" or "<?=" inside a filename or body field
    oversize          body larger than --max-body (default 8 MiB)

Bodies are truncated to 4 KiB and stored base64, because a real body can carry
credentials; the SHA-256 and length are kept so captures can be matched later.
"""

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MARKERS = {
    "upload_progress": re.compile(rb"PHP_SESSION_UPLOAD_PROGRESS"),
    "nested_names": re.compile(rb'name="[^"]{0,64}(\[[^"\]]{1,32}\]){3,}"'),
    "empty_file_part": re.compile(rb'filename=""'),
    "tool_boundary": re.compile(rb"boundary=[^\r\n]*(shellflow|nuclei|NeoMM2026)", re.I),
    "object_injection": re.compile(rb'filename="[^"]*\|O:\d+:"'),
    "php_in_filename": re.compile(rb'filename="[^"]*<\?php'),
    "huge_field_name": re.compile(rb"[^=&\r\n]{1048576,}\[[^\]]{1,32}\]="),
}

PHP_500 = (b"<br />\n<b>Fatal error</b>:  Allowed memory size of 134217728 bytes "
           b"exhausted (tried to allocate 20480 bytes) in "
           b"<b>Unknown</b> on line <b>0</b><br />\n")

HOME = (b"<!DOCTYPE html><html><head><title>Welcome</title></head><body>"
        b"<h1>It works!</h1></body></html>\n")


class Handler(BaseHTTPRequestHandler):
    server_version = "Apache/2.4.72"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    tarpit = 0.0
    max_body = 8 * 1024 * 1024
    logpath = "decoy.jsonl"
    lock = threading.Lock()

    def _log(self, rec):
        rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        line = json.dumps(rec, sort_keys=True)
        with self.lock, open(self.logpath, "a") as f:
            f.write(line + "\n")
        print(line, flush=True)

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        n = min(n, self.max_body)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        self._log({"method": "GET", "path": self.path,
                   "ua": self.headers.get("User-Agent", ""),
                   "peer": self.client_address[0]})
        if self.tarpit:
            time.sleep(self.tarpit)
        self._reply(200, HOME, "text/html; charset=UTF-8")

    def do_POST(self):
        body = self._body()
        hits = [k for k, rx in MARKERS.items() if rx.search(body)]
        if len(body) >= self.max_body:
            hits.append("oversize")
        rec = {
            "method": "POST", "path": self.path,
            "peer": self.client_address[0],
            "ua": self.headers.get("User-Agent", ""),
            "content_type": self.headers.get("Content-Type", ""),
            "length": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "markers": hits,
            "body_head_b64": base64.b64encode(body[:4096]).decode(),
        }
        self._log(rec)
        if self.tarpit:
            time.sleep(self.tarpit)
        if ("upload_progress" in hits or "nested_names" in hits
                or "empty_file_part" in hits or "huge_field_name" in hits):
            # Look like a worker that died during request startup.
            self._reply(500, PHP_500, "text/html; charset=UTF-8",
                        extra={"X-Powered-By": "PHP/8.4.26"})
        else:
            self._reply(200, HOME, "text/html; charset=UTF-8",
                        extra={"X-Powered-By": "PHP/8.4.26"})

    def _reply(self, code, payload, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Powered-By", "PHP/8.4.26")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        pass  # the JSONL record is the log


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--log", default="decoy.jsonl")
    ap.add_argument("--tarpit", type=float, default=0.0,
                    help="seconds to delay every reply")
    ap.add_argument("--max-body", type=int, default=8 * 1024 * 1024)
    a = ap.parse_args(argv)
    Handler.tarpit = a.tarpit
    Handler.max_body = a.max_body
    Handler.logpath = a.log
    srv = ThreadingHTTPServer((a.bind, a.port), Handler)
    print(f"php2shell decoy on http://{a.bind}:{a.port}/ -> {a.log} "
          f"(tarpit {a.tarpit}s, body cap {a.max_body} B)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("stopped", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
