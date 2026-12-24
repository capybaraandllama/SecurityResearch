# PHP2Shell exploitation observed: packet-to-process RCE evidence (2026-10-24)

- URL: https://github.com/0x4D31/honeypot-data/blob/main/reports/php2shell/2026-10-24-confirmed-rce.md
- Publisher: Adel Karimi (0x4D31), honeypot-data
- Published: 2026-10-24
- Retrieved: 2026-12-23
- Snapshot note: PARTIAL: the GitHub blob view elides long tables and excerpts ('...' markers in the capture). Full report is in the repository.

---

# PHP2Shell exploitation observed: packet-to-process RCE evidence
## Evidence and scope
The targets were disposable **phpot** honeypots presenting ordinary PHP-backed pages. The sensor records bidirectional network packets, Apache requests and worker PIDs, PHP errors, and Tetragon process/kernel events. We joined the packet flows to application and process records by source port, time, worker identity, and request sequence; no single alert or HTTP status was treated as proof of execution.

...

## Two observed exploitation episodes
### Episode A — `15.204.59.70`
The command tried to write `id` output to a temporary proof file and web roots, then invoke `wget`; the web-root writes met a read-only filesystem and `wget` was absent. The first full packet-to-process timeline appears below.

...

## Shared request fingerprint and exploit sequence
### HTTP fingerprint
The successful chains used HTTP/1.1 multipart POSTs to `/` and `/index.php`, no `User-Agent`, and a ten-character `C` multipart boundary. Request-header order was `Host → Content-Type → Transfer-Encoding → Connection` for chunked stages and `Host → Content-Type → Content-Length → Connection` for fixed-length stages. The first memory-pressure request had five numbered `q...=v` query parameters.

...

### Memory disclosure and ASLR adjustment
The public [9bie HTTP-only PoC](https://github.com/9bie/php2shell-bypass-aslr-exp/blob/d6f888ebd3f0e188bb662e16f23747afdf35e42f/exploit.py) uses the same type of relative calculation and request roles; [Wiz's PHP2Shell research](https://www.wiz.io/blog/php2shell-php-rce) describes the underlying PHP upload-progress/disclosure family.

...

## Case evidence: HTTP request to Apache child process
### Episode B: first confirmed execution
Later T2 shells used `curl` and `wget` variants. For example, at 16:50:49 Tetragon recorded `apache2 → /bin/sh → /usr/bin/curl` after B2, then a `tcp_connect` for `162.35.99.94:8080` in `TCP_SYN_SENT`. At 17:27:25 on T3 it recorded `apache2 → /bin/sh` with a `wget` command; Apache then emitted `wget: not found` and the worker crashed.

...

### Selected runtime records
These normalized records retain the observed command content, including proof paths. `[T1-honeypot-IP]` through `[T3-honeypot-IP]` replace addresses of the three targets, not the attacker endpoints. PHP and Apache lines are correlated by the request window; Tetragon records process parentage directly.

...

## Complete case index: 35 confirmed shell events
### Episode B: 32 shells across T1, T2, and T3
| Case | Shell time UTC | Source | Target | B2 port | Shell command string | Event ref |
| B01 | 16:46:59.197 | `162.35.99.94` | T2 | 47720 | PHP CLI `file_get_contents` | T2/539:74 |
| B02 | 16:48:14.685 | `162.35.99.94` | T2 | 58006 | PHP CLI `file_get_contents` | T2/539:94 |
| B03 | 16:49:31.689 | `162.35.99.94` | T2 | 35592 | PHP CLI `file_get_contents` | T2/540:16 |
| B04 | 16:50:49.133 | `162.35.99.94` | T2 | 60058 | `curl` | T2/540:34 |
| B05 | 16:53:18.121 | `162.35.99.94` | T2 | 55526 | `curl` | T2/540:52 |
| B06 | 16:55:55.136 | `162.35.99.94` | T2 | 40570 | `curl` | T2/541:19 |
| B07 | 16:58:26.497 | `162.35.99.94` | T2 | 57986 | `wget` invocation | T2/541:37 |
| B08 | 16:58:41.875 | `162.35.99.94` | T2 | 45880 | `wget` invocation | T2/541:51 |
| B09 | 16:59:00.644 | `162.35.99.94` | T2 | 56022 | PHP CLI `file_get_contents` | T2/542:11 |

...

## Appendix: representative request excerpts
These are shortened excerpts from complete TCP-reassembled requests in confirmed chains. `Host` is replaced with `example.invalid`; chunk framing is omitted from the displayed body, and ellipses or bracketed text mark omitted bytes. Body lengths and SHA-256 values refer to the complete decoded multipart bodies.

...

### A1 — memory-pressure request, episode A
```http
POST /?q0000000=v&q0000001=v&q0000002=v&q0000003=v&q0000004=v HTTP/1.1
Host: example.invalid
Content-Type: multipart/form-data; boundary=CCCCCCCCCC
Transfer-Encoding: chunked

--CCCCCCCCCC
Content-Disposition: form-data; name="PHPSESSID"

[NUL byte]
--CCCCCCCCCC
Content-Disposition: form-data; name="files[R00000...][a]..."; filename="A"
Content-Type: [repeated C bytes]

[remaining multipart parts omitted; 973 captured parts in total]
```

...

### B1 — memory-disclosure request, episode B
```http
POST / HTTP/1.1
Host: example.invalid
Content-Type: multipart/form-data; boundary=CCCCCCCCCC
Transfer-Encoding: chunked

--CCCCCCCCCC
Content-Disposition: form-data; name="PHPSESSID"

a
--CCCCCCCCCC
Content-Disposition: form-data; name="PHP_SESSION_UPLOAD_PROGRESS"

k0
--CCCCCCCCCC
Content-Disposition: form-data; name="f0000ffff..."

[repeated filler and remaining multipart parts omitted; 918 parts in total]
```

...

### B2 — execution-stage request, episode B
```http
POST /index.php HTTP/1.1
Host: example.invalid
Content-Type: multipart/form-data; boundary=CCCCCCCCCC
Content-Length: 451384

--CCCCCCCCCC
Content-Disposition: form-data; name="s000000000"

[binary, address-dependent content omitted]
[additional s*, t*, and session-progress fields omitted; 998 parts in total]
```
