# PHP2Shell lab — Apache mod_php, one worker, two PHP builds

**Scope.** You build a local Apache 2.4 + mod_php range with PHP 8.4.26
(vulnerable) and 8.4.27 (fixed), send the same requests to both, and read the
difference in the logs. Nothing here leaves `127.0.0.1`, and nothing in the
lab reaches code execution. Running any of it against a host you do not own
is a criminal offence.

**Time.** Build 10–15 min on 12 cores (mostly compiling), exercises 60–90 min.

---

## 1. What this lab reproduces, and what it does not

Reproduced and verified on 2026-12-23 in this environment (quoted output below):

1. A ~72 KB multipart body drives request startup into a memory-limit fatal
   on PHP 8.4.26, before the target script runs, with the exact error shape
   Datadog published: `Allowed memory size ... exhausted ... in Unknown on
   line 0`.
2. The same request on PHP 8.4.27 completes normally and the script executes.
3. The request never needs application code: the document root is a
   three-line script that only prints its SAPI and version.
4. Session upload progress creates session records for a request that never
   calls `session_start()` — visible as `/tmp/sess_*` files after a request
   that then died during startup.
5. The published interim mitigation (`memory_limit=-1` plus
   `session.upload_progress.enabled=0`) removes the trigger in this range.

**Not reproduced, and not claimed:**

- Code execution. Turning the interrupted insertion into `system()` needs
  heap grooming and an ASLR defeat; public exploits that do this exist and
  were confirmed by Trail of Bits and by a honeypot operator against PHP
  8.4.26, but this lab does not re-implement them.
- The PHP-FPM path of CVE-2026-109619, which needs an application-level
  decode after startup.
- The PHP 8.5 `fatal_error_backtraces` path, and the OPcache type-confusion
  primitive Wiz described.
- `suricata -T` on the bundled rules: Suricata is not installed here.

If you want a full chain, use a published exploit against the same range and
expect to tune offsets to the build — that tuning is the lesson, not a
shortcut around it.

---

## 2. Build

Requirements: gcc, make, curl, python3, ~2 GB disk. No root: Apache listens
on 8080 and runs as you.

```bash
cd lab
./range/build-range.sh                     # downloads and builds everything
```

It builds APR 1.7.6, APR-util 1.6.6, PCRE2 10.45, httpd 2.4.72, then PHP
8.4.26 and 8.4.27 against `--with-apxs2`, installing under
`~/.local/p2s` (override with `P2S_PREFIX`). Each PHP build produces
`mods/libphp-<version>.so`; the range script switches between them.

```bash
./range/build-range.sh --start 8.4.26
curl -s -i http://127.0.0.1:8080/
```

Expected:

```
HTTP/1.1 200 OK
Server: Apache/2.4.72 (Unix) PHP/8.4.26
X-Powered-By: PHP/8.4.26
Content-Type: text/plain;charset=UTF-8

ok sapi=apache2handler php=8.4.26
```

`sapi=apache2handler` matters: the confirmed exploit path is mod_php's
unconditional request shutdown after a failed startup [3][6]. The range is
deliberately single-worker (`StartServers 1`, `MaxRequestWorkers 1`) and
`memory_limit = 16M`, `post_max_size = 64M`, which is the configuration
Datadog used to reproduce the bug [8].

---

## 3. Run the A/B

```bash
cd lab
./run-experiments.sh
```

It restarts the range per build, empties the logs, sends four requests, and
writes `evidence/<vuln|fixed>-<version>-{access,error}.log` plus a transcript.

### Results, as produced here

| Request | PHP 8.4.26 (vulnerable) | PHP 8.4.27 (fixed) |
|---|---|---|
| `GET /` | 200, `sapi=apache2handler php=8.4.26` | 200, `php=8.4.27` |
| 300 nested empty-file parts, depth 40 (73,698 B) ×3 | 500 ×3; fatal `tried to allocate 20480 bytes` | **200 ×3, script ran** |
| one 8 MB urlencoded field name | 500; fatal `tried to allocate 2105344` / `4197581 bytes` | 500; fatal `tried to allocate 4202496` / `6299648 bytes` |
| real file part + 20 MB fill (session path) | 500; fatal during startup | 500; fatal during startup |
| worker PID before/after | unchanged, no segfault | unchanged, no segfault |
| `/tmp/sess_*` files created | yes, by requests that never called `session_start()` | yes |

The error line, verbatim from `evidence/vuln-8.4.26-error.log`:

```
[Wed Dec 23 02:42:00 2026] [php:error] [pid 335449:tid 335449] [client 127.0.0.1:...] PHP Fatal error:  Allowed memory size of 16777216 bytes exhausted (tried to allocate 20480 bytes) in Unknown on line 0
```

`in Unknown on line 0` is the tell: PHP died while parsing the request, not
inside the script. The response is a bare 500 with an Apache error page —
there is no application stack trace because the application never started.

### What the difference means

On 8.4.27 the nested multipart request does not die at all; the script runs
normally three times out of three. That is consistent with the patch moving
from `longjmp()` on OOM to a delayed soft OOM at the next safe point plus a
hard `_exit(137)` at a higher threshold, which is how the advisory describes
the fix [2][8]. Note the single-huge-field request still fatals on both
builds: the patch does not make OOM impossible, it removes the inconsistent
state that shutdown would otherwise consume. Do not read "no crash" as
"not vulnerable" on a patched build, or "crash" as "exploited" on an
unpatched one — the published exploits deliberately do not crash the worker
[8].

---

## 4. Exercise: the app-independent session path (CVE-2026-109619 shape)

1. Start 8.4.26 with the stock lab ini.
2. Ask the range for the session files before you start:
   `ls /tmp/sess_* 2>/dev/null | wc -l`
3. Send one upload with a real file part followed by a 20 MB fill field:
   `./poc/oom_trigger.py --trigger --real-file --fill 20000000`
4. Count the session files again. The request died during startup and the
   application never ran, yet a `sess_<id>` record exists: the session
   extension acted before module activation, which is precisely the ordering
   the advisory describes [3][6].
5. Now send the consumer shape — `PHPSESSID` and `PHP_SESSION_UPLOAD_PROGRESS`
   with no file part — and check the logs.

What was observed here: the producer request fataled during startup and the
consumer returned 200 with no warning and no crash. The consumer path runs,
but without heap shaping the stale pointer is not made to point anywhere
interesting. This is the honest outcome for an unshaped attempt, and the
reason the case study treats RCE as a separate, harder step [8].

Record in your write-up: which of the two requests is the producer, which is
the consumer, and what has to be true for the second one to be dangerous.

---

## 5. Exercise: does the mitigation actually mitigate?

The published interim guidance is `memory_limit=-1` for CVE-2026-109618 and
`session.upload_progress.enabled=0` for the session path, with the explicit
warning that neither is a fix [1][2][3].

```bash
./range/build-range.sh --stop
./range/build-range.sh --start 8.4.26 --set memory_limit=-1 --set session.upload_progress.enabled=0
./poc/oom_trigger.py --trigger --parts 300 --depth 40
./poc/oom_trigger.py --trigger --urlencoded --huge-name-bytes 8000000
```

Observed here: both requests return 200 with `ok sapi=apache2handler
php=8.4.26` and the error log stays empty. The trigger is gone.

Then answer, with the advisories open:

- What did you give up? (No per-request memory cap: one request can now take
  the box's memory, and `RLIMIT_AS`/`RLIMIT_DATA` are explicitly *not* a
  substitute because they reintroduce allocation failure [2].)
- Why is `session.upload_progress.enabled=0` not enough on its own for
  109618? (It is not the producer for that bug.)
- Why did the fix have to change error handling rather than the hash table?
  (The counters are still incremented before the key allocation in 8.4.27 and
  in 8.5.12 — Datadog checked [8].)

---

## 6. Exercise: detection, on real logs

```bash
cd detection
python3 triage_php2shell.py --access ../evidence/vuln-8.4.26-access.log --error ../evidence/vuln-8.4.26-error.log
```

Observed:

```
high   2026-12-23T02:41:14  correlated_exploitation  127.0.0.1  suspicious POST within 120s of startup_oom on the same service
medium 2026-12-23T02:40:36  startup_oom              -          fatal during request startup, before any script ran
...
medium 2026-12-23T02:41:14  suspicious_request       127.0.0.1  multipart POST; body 20004676 bytes
exit=1
```

Against the fixed build's logs it returns only the two `startup_oom` lines
and exit 0, because the nested-multipart request produced no error at all.
That asymmetry is the detection lesson: a successful exploit attempt can
leave *fewer* log lines than a failed one.

Then: `./validate_detections.py` (needs PyYAML) checks the Sigma UUIDs and
the single-condition rule and the Suricata rule structure. It does not run
`suricata -T`; say so in your report.

---

## 7. Request anatomy

`poc/oom_trigger.py --selftest` builds and re-parses the body without a
network. The shape, and why each field is there:

| Field | Job |
|---|---|
| `PHPSESSID` (multipart field) | fixes the session record name so the session stage is predictable [9] |
| `PHP_SESSION_UPLOAD_PROGRESS` | makes the session extension run during multipart parsing, before module activation [6][8] |
| `files[R00001][a][a][a][a]` with `filename=""` | six `$_FILES` entries per part, no file data, not counted against `max_file_uploads`, and each nested level multiplies the hash tables — cheap memory pressure from a small body [6] |
| 8 MB `[...]=1` field name (urlencoded) | the single-allocation variant: the key copy itself crosses `memory_limit` [8] |
| 20 MB `pad` field | pushes a request that already published session state over the limit [6][9] |

Tools seen in the wild used the same primitives with different packaging:
`shellflow-php2shell` boundaries, `--NeoMM2026` boundaries, Nuclei templates,
and filename payloads such as `x|O:8:"stdClass":0:{}` [9].

---

## 8. Troubleshooting

| Symptom | Cause here | Fix |
|---|---|---|
| `Invalid command 'User'` | `mod_unixd` not loaded | the template loads `mod_unixd.so`; keep it |
| `Unrecognized LogFormat directive %O` | `%O` needs `mod_logio` | the template loads `mod_logio.so` |
| `404` on `GET /` | `DirectoryIndex` unset | template sets `index.php` |
| `mkdir: Permission denied` during build | installed to `/opt` | build under `$HOME` (`P2S_PREFIX`) |
| Build stops at `pcre(2)-config for libpcre not found` | distro has no PCRE2 headers | the script builds PCRE2 and puts it on `PATH` |
| 500 on every request, no PHP fatal | PHP not loaded | check `LoadModule php_module` path in `$PREFIX/<ver>/httpd.conf` |
| Trigger returns 200 with no fatal | `memory_limit` too high for the body size, or you are on 8.4.27 | lower the limit or raise `--parts`/`--depth` |

---

## 9. Cleanup

```bash
./range/build-range.sh --stop
rm -f /tmp/sess_p2slab*
```

`~/.local/p2s` holds the two PHP builds plus logs; delete it to reclaim about
1.5 GB. The repository itself keeps only sources, scripts and the captured
evidence logs.

---

## 10. Marking notes

What separates a good report from a weak one:

- It states which build produced which line, and does not generalise one
  build's behaviour to the other.
- It distinguishes "the fatal happened" from "the bug was exploitable", and
  says which one the lab demonstrated.
- It explains why the fixed build's success on the nested request is evidence
  about error handling, not about the absence of the underlying pattern.
- It does not claim the WAF/Sigma rule stops the attack.
