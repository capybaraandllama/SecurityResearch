# `lab_poc.py` — a check-only NemesIIS PoC

## What it does

Two modes, one request each:

```
stock   the WinSxS web-admin page, outside the web root   (no app files needed)  <- verified
page    any .aspx in the web root that compiles as VB     (blocked by URL limits
                                                           on a shallow web root)
```

`stock` is the route to teach: on a default Server 2022 + .NET 4.8.04161 with
`targetFramework` 4.5 it returns HTTP 200 and the identity of the worker
process. `page` is included because the failure is instructive — see
`../LAB-GUIDE.md` §2.3 and the exact `maxUrlLength` exception in the guest's
event log.

The injected VB sets nothing, reads nothing and starts nothing. It writes a
marker plus the worker identity into the response:

```
[+] EXPLOITED - attacker VB executed in w3wp.exe
[+] identity: NEMESIIS-LAB:lab7ad2b0:NEMESLAB:iis apppool\defaultapppool
```

That is enough to prove arbitrary code execution — if the server will compile
and run *this*, it will compile and run `Process.Start`. Building the command
channel is left to the instructor, on purpose: the learning objective is the
bug, not the toolkit.

## What it deliberately does not do

* no command execution, no file writes, no `%TEMP%\o`/`%TEMP%\e` file dance
* no WinSxS enumeration loop (the lab report gives you the directory; brute
  forcing a candidate list against a host you do not own is the part that gets
  people arrested)
* no evasion, no payload staging, no persistence

If you want the full thing for an instructor demo, use the public exploit or
the Metasploit module referenced in `../../references.md`, on the same
isolated range.

## Why the request looks like that

| Fragment | Purpose |
|---|---|
| `/(X(A))/` | cookieless session wrapper — the stale `savedQuery` pointer in `aspnet_filter.dll` is what lets `\..` reach the path |
| `:<U+201D>,1)` | leading colon forces the weak path check; the curly quote closes the generated `#ExternalSource("…` string |
| `<U+2028>` | a newline to VB, a legal filename character to Windows |
| `#If P=0 … #EndIf` | survives the file name being inserted several times |
| `Shared Sub New` | runs on type instantiation, before ASP.NET throws the traversal exception |
| `/.../…` ×`--dots` | legacy path handling: every 2+ dots collapses to `..` |
| `/Windows/WinSxS/…/default.aspx` | a page that compiles as VB and ships with Windows |
| `/ssss…/..?` | normalises `Request.Path` back to `/` so the colon/length checks pass |
| `\..\..` ×n | walks the physical path back down to the real file |
| `?x` | the "query" that is really path data |

`n` is computed as `1 + dots + len(components) + 1` so the path-info tail
cancels exactly the segments before it. If you change the landing path, the
count changes with it — that is the arithmetic students are asked to derive.

## Nonces

`Shared Sub New` is a type initialiser: it runs once per compiled virtual
path. Every run therefore needs a fresh nonce (the script generates a random
one; `--nonce` pins it). Replaying the same nonce gives a 500 and no marker —
which is also the behaviour you want students to explain.

## Budgets

* **Segment length** — `http.sys` `UrlSegmentMaxLength` (default 260) applies
  to the *decoded* segment. The check payload is ~218 characters; adding a
  header round-trip pushes it over.
* **URL length** — `maxUrlLength` (default 260) applies to `Request.Path`,
  which the path-info tail reduces to `/`, so it does not constrain you on the
  `stock` route the way it does on the naive `.../page.aspx` route.
* **One-shot per virtual path** — `Shared Sub New` runs once per compiled
  type, hence the nonce in the trailing `'<nonce>` comment.

## Usage

```bash
python3 lab_poc.py stock --target http://127.0.0.1:8080 \
  --winsxs x86_netfx4-aspnet_webadmin_b03f5f7f11d50a3a_4.0.14305.0_<hash>

python3 lab_poc.py page --target http://127.0.0.1:8080 --page /v.aspx

python3 lab_poc.py stock --target http://127.0.0.1:8080 --winsxs <dir> --dry-run
```

Exit codes: `0` marker seen, `1` no marker. `--dry-run` prints the request
path and the segment length without sending it.

## Limits

* Plain HTTP/1.1, `Connection: close`. Behind a proxy that normalises dots or
  percent-escapes, the traversal never arrives — that is a property of the
  proxy, not a bug in the PoC.
* No proxy/TLS customisation beyond `--verify-tls`; use `socat` or an SSH
  tunnel if the lab needs one.
* Does not detect "500 with marker" automatically in every variant; check the
  body text and headers rather than the status line. See the case study, §4.
