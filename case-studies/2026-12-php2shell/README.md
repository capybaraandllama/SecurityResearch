# CVE-2026-109618 / CVE-2026-109619 — PHP2Shell: pre-auth RCE in PHP's request startup (PHP core)

**Course case study — 4th year undergraduate security module**
Module fit: web security / memory safety · Lab time: 3–4 hours
Last research pass: 2026-12-23

---

## 1. At a glance

| | |
|---|---|
| Name | PHP2Shell |
| CVEs | CVE-2026-109618 (RCE via OOM corruption), CVE-2026-109619 (RCE via stale global state) |
| Component | PHP core: request parsing, Zend hash table insertion, error handling, session upload progress, OPcache |
| Reachable through | Any SAPI that serves HTTP. Confirmed exploit: Apache with mod_php; PHP-FPM via an application decode path [2][3][7] |
| Class | Use-after-free / uninitialised-memory use (CWE-416, CWE-824, CWE-755, CWE-1325, CWE-1419) [2][3] |
| CVSS | 9.2 (CVSS v4.0), both, `AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` [2][3] |
| Auth required | None. Exploitation happens before application code, so application auth cannot block it [7][8] |
| Fixed | PHP 8.5.12, 8.4.27, 8.3.36, 8.2.35 (21 Oct 2026); source backports for 7.4–8.1 [1][10] |
| Exploited in the wild | Yes. Pre-disclosure attempt on 17 Oct 2026; CISA KEV 26 Oct 2026 [11][12] |
| Discoverers | Calif (Ryan Austin), OpenAI, Wiz — coordinated with the PHP security team [6][7][17] |
| Related | CVE-2026-115560, CVE-2026-129182, CVE-2026-129474, CVE-2026-151113, CVE-2026-150630 — the follow-on variants [16][18][19][20][21] |

Two memory-safety bugs in PHP's request lifecycle let an unauthenticated
request execute code as the web worker, or read that worker's memory, before
the target script runs. The one sentence to remember: **the bug is not in
your application, so nothing your application does — authentication,
filtering, input validation — is in the path of the attack.**

---

## 2. Why this case is worth teaching

1. **It separates "patchable library" from "the runtime itself".** A flaw in
   the interpreter under every PHP app cannot be fixed by updating the app,
   and the patch requires restarting every worker because the vulnerable code
   is resident in memory [1][10]. Students who have only patched frameworks
   meet the harder version of the problem.
2. **It is a textbook case of a broken invariant, not a broken function.**
   `nNumUsed` is incremented before the key it describes is allocated, so
   teardown can walk a bucket that was never initialised [6][8]. The fix
   changes error handling, not the ordering — an honest lesson in how real
   patches compromise [8].
3. **It shows the SAPI as a security boundary.** The same heap corruption is
   exploitable under mod_php, which shuts a request down even when startup
   failed, and is discarded under PHP-FPM, which kills the child [2][6].
   Students learn that "same PHP version" is not "same exposure".
4. **It is the first widely discussed "AI-assisted exploitation" case.**
   Both discovering teams used frontier models to find and weaponise a bug
   that had sat in the code for two decades, and AWS observed exploitation
   before the embargo lifted [6][7][12][22]. The ethics and the economics are
   both examinable.
5. **Its telemetry is ambiguous on purpose.** A successful exploit can return
   HTTP 200, leave the worker alive and produce two log lines [8]. Building a
   detection that survives that is a better exercise than matching a CVE
   string.

---

## 3. Background

PHP runs roughly 69% of websites whose server-side language is known [10].
Every request goes through the same startup sequence in `main/main.c`:
superglobals are built, the multipart body is parsed, and only then are
extension request-initialisers (`RINIT`) called [6]. The ordering is the
vulnerability's habitat:

```
php_request_startup()
  ├─ php_hash_environment()      ← parses $_POST, $_FILES, multipart
  │    └─ session upload progress may run here, before modules are "activated"
  ├─ zend_activate_modules()     ← RINIT for every extension
  └─ PG(modules_activated) = 1

script executes
  └─ php_request_shutdown()      ← destroys request heap
```

Three defaults matter to the chain:

- `memory_limit` is finite (128 MiB stock), which gives an attacker a
  predictable allocation to fail [2].
- `session.upload_progress.enabled` is on by default, and its handler runs
  during body parsing without any call to `session_start()` [3][8].
- `expose_php` is on by default, so `X-Powered-By: PHP/8.4.26` tells a scanner
  exactly what it is talking to — visible in this lab's own responses
  (`lab/evidence/`), and why version inventory is the first remediation step
  [1][10].

`post_max_size` looks like a barrier but is compared against the *declared*
`Content-Length`; a chunked or lengthless request, or one that decompresses
after the check, can deliver far more decoded body than the limit [6]. And a
multipart part with `filename=""` carries no file data, is not counted against
`max_file_uploads`, and still creates six `$_FILES` entries per part — each
nested level multiplying the hash tables PHP builds for them [6].

This was not a new idea in 2026. Stefan Esser found the first
memory-limit-triggered PHP bug in 2004; bug #78876 reported the OOM/cleanup
problem in 2020; the 2024 OSTIF/Quarkslab audit rediscovered it without
proving exploitation, so it was not fixed [6][17]. The PHP Foundation's own
post-mortem calls the years of delay "a structural failure" of process and
resourcing [17].

---

## 4. How the vulnerability works

Both CVE records describe the same three-step shape in different words: an
operation is interrupted, its bookkeeping is left behind, and later code
trusts it [4][5].

### 4.1 CVE-2026-109618 — an interrupted insertion

PHP stores form fields in a hash table. Inserting a new string key runs, in
this order [6][8]:

```c
idx = ht->nNumUsed++;
ht->nNumOfElements++;
p = ht->arData + idx;
p->key = key = zend_string_init(str, len, persistent);  /* may bail out here */
p->h = ZSTR_H(p->key) = h;
ZVAL_COPY_VALUE(&p->val, pData);
```

The counters are advanced **before** the allocation that can fail. When
`zend_string_init()` hits `memory_limit`, PHP's `longjmp()` abandons the
insertion: the bucket is counted but its key and value are never written.
Teardown then does exactly what the counters told it to [6]:

```c
for (p = ht->arData; p != ht->arData + ht->nNumUsed; p++) {
    i_zval_ptr_dtor(&p->val);      /* interprets stale bytes as a zval */
    if (p->key) zend_string_release(p->key);
}
```

The stale bytes are whatever the allocator last put there. An attacker who
controls them controls a `zval` — type, pointer, and the destructor path that
follows. Datadog's reproduction walks it in three stages: reach the
interrupted insertion with an oversized key, groom the freed 320-byte block
so the unfinished bucket holds a fake array, then point the array's destructor
callback at `system()` [8].

The SAPI decides whether teardown ever happens [2][6]:

```
startup fatal
 ├─ mod_php:  php_apache_request_ctor fails → zend_bailout, but
 │            php_apache_request_dtor() still calls php_request_shutdown()
 │            → destroys $_POST/$_FILES → consumes the stale bucket
 └─ PHP-FPM:  startup failure → fcgi_finish_request, php_module_shutdown,
              exit(FPM_EXIT_SOFTWARE) → child gone, no second request
```

Apache reaches the teardown and is exploitable pre-auth on any script; FPM
loses the worker and needs a different path (4.2).

### 4.2 CVE-2026-109619 — state that outlives its request

A worker keeps globals that point into the current request's heap: error
state, session state, the unserialiser's bookkeeping, OPcache maps. Each must
be reset before the heap is freed. A fatal error can skip the reset, or a late
diagnostic can repopulate the global after the reset has already run. The next
request on the same worker then reads, frees or branches on state that points
into freed memory [3].

Exploitation needs a **producer** and a **consumer** [3]:

- Producer: a reachable operation that publishes request-owned state (a fatal
  during an upload, an uncaught error inside `__call()`, an aborted decode).
- Consumer: something that runs before normal initialisation resets it — an
  INI diagnostic applied from `.htaccess`/`php_value`, or session upload
  progress, which reaches session handling before `RINIT` [3][6].

Confirmed cases in the advisory: the PHP 8.5 fatal-error backtrace (RCE on
mod_php), and session upload progress (RCE on mod_php and, with an
application-level decode after startup, on FPM) [3].

Wiz reported four concrete primitives under the two CVEs: an upload-progress
unserialiser use-after-free, an application-agnostic memory disclosure that
URL-encodes worker heap into a `PHPSESSID` cookie, a fatal-error backtrace
use-after-free, and an OPcache type confusion across workers [7]. Calif's
write-up adds the mechanism for the disclosure: a stale `PS(id)` pointer is
trusted as a live `zend_string` and its contents are emitted in the response
cookie [6][7].

### 4.3 Exploit anatomy

| Fragment | Job it does | Component confused |
|---|---|---|
| `PHP_SESSION_UPLOAD_PROGRESS` part + a real file part | starts session handling during body parsing, publishing request-owned pointers | session extension, before `RINIT` [6] |
| `files[R00001][a][a][a][a]` with `filename=""` ×hundreds | inflates native arrays to exhaust `memory_limit` from a sub-1 MB body | multipart parser + `$_FILES` construction [6] |
| Long field name ending `[x]` (3–60 MB, urlencoded) | makes the *key copy* the failing allocation | `_zend_hash_str_add_or_update_i` [6][8] |
| `PHPSESSID` field | fixes the session file name so the next stage is predictable | session store [9] |
| Second request with `PHPSESSID` + upload progress, no file part | reaches `MULTIPART_EVENT_END` without the early reset, consuming the stale session ID | session cleanup [6] |
| Filename carrying `x\|O:8:"stdClass":0:{}` or `<?php ...` | stages a serialised object or PHP code in the session file | session serialiser [9] |
| Heap fill of a chosen size class (e.g. 276 bytes → 320-byte block) | places controlled bytes where teardown will read a bucket | Zend memory manager [8] |

### 4.4 Failure modes that look like success

- **HTTP 200 with the fatal in the body.** The refined public exploit returns
  200, reports the memory error in the response, and finishes in ~3 s; the
  Apache worker keeps running [8]. A dashboard keyed on 5xx sees nothing.
- **No crash.** Worker crashes indicate a *wrong guess* at an address, not a
  failed attack. A complete chain can produce two to four memory-exhaustion
  errors and then go quiet [8].
- **The patch does not remove the pattern.** `zend_hash.c` still increments
  the counters before allocating, in 8.5.12 as well [8]. A build that no
  longer dies on a given request is not proof that the class of bug is gone.

---

## 5. Timeline

| Date (2026) | Event |
|---|---|
| 2004 | Stefan Esser finds the first PHP memory-limit RCE; exploit not released [6] |
| 2020 | Bug #78876: long multipart variables cause OOM and temp-file leakage; not treated as security [6][17] |
| 2024 | OSTIF/Quarkslab audit rediscovers the OOM issue; exploitation unproven, left unfixed [6][17] |
| 30 Jul | Calif joins OpenAI's Patch the Planet; PHP chosen as a target [6][22] |
| 1 Aug | Calif finds the first OOM-fatal and an RCE path against WordPress [6] |
| 19–21 Aug | Wiz finds and confirms pre-auth RCE on Drupal and WordPress [7] |
| 11 Aug | Calif reports the first bug to PHP [6] |
| 14–15 Aug | Calif shares an RCE PoC; PHP confirms it works [6] |
| 21 Aug | Calif reports the second bug [6] |
| 21 Sep | PHP acknowledges the Wiz reports and starts the coordinated fix [7] |
| 8 Oct | PHP publishes an advance notice of a critical release [23] |
| 17 Oct | AWS MadPot records an exploitation attempt from anonymised infrastructure — four days before disclosure [12] |
| 20 Oct | CVE IDs leak; PHP moves the release forward by a day [10] |
| 21 Oct | Fixed releases 8.5.12, 8.4.27, 8.3.36, 8.2.35; public disclosure ~13:30–14:00 UTC [1][10][13] |
| 21 Oct | First public PoCs appear within hours of the embargo lifting [12] |
| 23 Oct | Informational advisory for CVE-2026-115560 (session serialiser mismatch) [16] |
| 24 Oct | Honeypot operator confirms real RCE against three PHP 8.4.26 sensors [15] |
| 26 Oct | CISA adds both CVEs to KEV, remediation due 29 Oct; updated Windows builds fix a separate Brotli bug [10][11] |
| 26 Oct | Dream Research reports a chain with CVE-2026-46300 (Fragnesia) used for root on 24 firewalls; not independently confirmed [10] |
| 19 Nov | PHP 8.5.13/8.6.0 fix two more backtrace use-after-frees, one an incomplete fix of 109619 [18][19][23] |
| 1 Dec | NCSC-NL inventory: 980 products tracked, 211 vulnerable, 222 fixed [14] |
| 17 Dec | PHP 8.5.14/8.6.1 fix two further mod_php memory-corruption bugs in the same family [20][21][23] |

The number that matters: **patch to working exploit was hours**, and the
first attempt predates the patch by four days [12].

---

## 6. Impact and real-world telemetry

Confirmed impact is code execution as the web worker, and — independently of
RCE — unauthenticated disclosure of worker memory that may contain passwords,
tokens, API keys and certificates belonging to other requests [7]. Wiz
demonstrated pre-auth RCE on current WordPress, Drupal, Joomla and Magento
container images; Calif lists eleven applications, including MediaWiki,
Roundcube, phpMyAdmin, Nextcloud, Laravel and Symfony [6][7]. None of those
applications was flawed: they were simply running the interpreter.

Scale, with the usual caveats:

- 69.3% of websites with a known server-side language run PHP [10].
- Rough estimates from researchers put internet-exposed PHP hosts at 1.3M
  (Silas Cutler) and 1.9M (Shodan query by Henk Poley); these are estimates,
  not measurements [10].
- Zscaler's decoy mesh saw 1,156 exploitation attempts from 156 unique IPs
  against 70 organisations in the first 48 hours [9].
- One honeypot operation recorded 35 confirmed shell events across three
  sensors running 8.4.26, with packet-to-process correlation [15].
- NCSC-NL's product inventory (980 products, 211 vulnerable) shows the
  problem is not only websites: appliances and management interfaces embed
  PHP and cannot always be updated [14].
- Trail of Bits confirmed working exploits against pre-patch 8.2–8.5, with
  shells on MediaWiki, Symfony, Laravel and phpBB [10].
- Dream Research's firewall campaign is a **claim**: 24 internet-facing
  firewalls plus one management server, some in a "US government-affiliated
  environment", using a non-public exploit with per-version offsets. Tenable
  explicitly did not confirm it [10].

### 6.1 Indicators worth knowing

Request layer [8][9][15]:

```
POST /                       no User-Agent
Content-Type: multipart/form-data; boundary=----shellflow-php2shell
Content-Type: multipart/form-data; boundary=--NeoMM2026
Content-Type: multipart/form-data; boundary=CCCCCCCCCC
name="PHP_SESSION_UPLOAD_PROGRESS"     value "pwn"/"shellflow_poc"/"k0"
name="files[R00001][a][a][a]"          filename=""      (hundreds of parts)
filename="x|O:8:\"stdClass\":0:{}"                      (session object injection)
filename="<?php system('echo exploited > pwned.txt'); ?>"
query string: ?q0000000=v&q0000001=v&q0000002=v&q0000003=v&q0000004=v
```

Error and process layer [8][15]:

```
PHP Fatal error:  Allowed memory size of 16777216 bytes exhausted
(tried to allocate 3500032 bytes) in Unknown on line 0
AH00052: child pid 4211 exit signal Segmentation fault (11)
apache2 (www-data) └── sh -c <command> └── bash   [outbound to attacker host]
```

Response layer [7][8]:

```
Set-Cookie: PHPSESSID=<long percent-encoded or binary-looking value>; path=/
```

Selected source addresses published by the vendors — shared, anonymised
infrastructure, not attribution: 103.216.220.92 (17 Oct), 31.223.184.166,
37.19.200.5, 134.209.159.64, 103.114.163.188, 95.217.98.37 [12];
169.58.138.154, 23.226.136.36, 78.17.70.38, 135.136.21.120, 81.17.100.107 [9].

---

## 7. Detection

Three layers, none sufficient alone. Runnable artefacts are in
`lab/detection/`; the triage script's output on real lab logs is quoted in
`lab/LAB-GUIDE.md` §6.

| Layer | What it sees | What it misses | False positives |
|---|---|---|---|
| Request (proxy/WAF/access log) | multipart with upload-progress fields, hundreds of parts, nested names, tool boundaries, oversized field names, missing UA [8][9] | a custom client that sends plain multipart; encrypted or unpiped traffic; bodies the WAF truncates before the interesting bytes | forms that legitimately post `PHP_SESSION_UPLOAD_PROGRESS`; API clients with no UA |
| PHP / server error log | `Allowed memory size ... in Unknown on line 0` (fatal during startup), worker segfaults, session decode failures [8] | a clean exploit that produces two lines and stops; the fixed build's silent success on the same request | large legitimate uploads, memory-hungry cron jobs |
| Process | a web worker spawning `sh`, `curl`, `wget`, or an interpreter — the strongest single signal [8][15] | in-process execution with no child process; application code that legitimately shells out | image/PDF tooling, backups, control panels |

Bundled here: `triage_php2shell.py` (access + error log correlation, with a
`--selftest`), two Sigma rules (worker→shell process creation; scanner
fingerprint), four Suricata rules (upload-progress body, known boundaries,
`|O:` filename, nested empty-file parts), and hunting queries for Splunk,
Elastic and KQL. The Suricata rules were structure-checked, not run through
`suricata -T`; the lab guide says so.

The detection lesson to teach: **the exploit can be quieter than the scan.**
On the patched build in the lab, the same request that kills 8.4.26 produces no
log line at all [lab].

---

## 8. Mitigation

Ordered by what actually works:

1. **Patch, then restart every worker.** 8.5.12, 8.4.27, 8.3.36, 8.2.35, or a
   vendor build with the backport [1][10]. Installing a package does not patch
   a running PHP-FPM pool or Apache parent; Google Cloud's guidance (with
   Mandiant input) adds that workers hold the vulnerable code until restarted,
   and that memory should be captured from hosts showing probing *before*
   restarting, because restart destroys the evidence [10].
2. **Handle the builds that will not get a fix.** 8.1 and older are EOL; the
   PHP project published minimal source backports for 7.4–8.1 only, so
   distributions and appliance vendors must carry them [1][10]. Zscaler's
   advice — deactivate or isolate unpatchable instances — is the honest
   option for an appliance you cannot rebuild [9].
3. **Interim configuration, knowing what it does not cover.** For 109618,
   `memory_limit=-1` enforced administratively (not overridable per request)
   removes the predictable failure that the confirmed exploit needs — at the
   cost of removing the memory ceiling, and it is still not complete because a
   real allocation failure can re-reach `longjmp()` [2]. Explicitly **do not**
   use `RLIMIT_AS`/`RLIMIT_DATA`: they reintroduce allocation failure on
   purpose [2]. For 109619, `session.upload_progress.enabled=0` and, on 8.5,
   `fatal_error_backtraces=0`, applied before request parsing and followed by a
   worker restart [3][10]. Frontend limits on decoded body size, part count,
   header count and nesting depth reduce DoS exposure but do not fix either
   bug [2].
4. **Front the PHP tier with something that parses like an attacker.** WAF
   rules from Cloudflare and others block the known shapes and were pushed
   before many sites could patch [10]; they only see traffic that traverses
   them, and only as much of the body as they inspect [8].
5. **The uncomfortable part.** The 8.4.27/8.5.12 releases carried an unrelated
   SimpleXML crash regression (php-src #24488) that pushed some teams to delay
   [10]; the fixes for 109619 were themselves incomplete twice, in November
   and December [18][19][20][21]. Budget for a second patch cycle.

---

## 9. The lab

`lab/LAB-GUIDE.md` builds Apache 2.4.72 with mod_php against PHP 8.4.26 and
8.4.27 on one box, no root, one prefork worker, `memory_limit=16M`, and a
three-line application that only prints its SAPI — so nothing in the result
can be attributed to application code. It then sends the same four requests to
both builds and reads the difference.

Verified here on 2026-12-23: a 73,698-byte multipart body produced
`PHP Fatal error: Allowed memory size of 16777216 bytes exhausted (tried to
allocate 20480 bytes) in Unknown on line 0` on 8.4.26 and a bare 500, while
8.4.27 answered 200 and ran the script; session files appeared for requests
that never called `session_start()`; and the published mitigation
(`memory_limit=-1` + `session.upload_progress.enabled=0`) removed the trigger.
Code execution is **not** reproduced — the guide says what that would take and
links the primaries that did it [8][10][15].

Safety, one line: it is a loopback-only range built on your own machine; point
none of it at anything you do not own.

---

## 10. Exercises

Weights sum to 100. Each asks for an artefact, not an opinion.

1. **Build and baseline (10%).** Build both PHP versions, start 8.4.26, and
   submit `GET /` plus one benign multipart upload. Hand in: the response
   headers, the `sapi=` line, and the worker PID before and after. Shows you
   can tell a working range from a broken one.
2. **Reproduce the startup fatal (15%).** Send the nested empty-file request
   and hand in the exact error-log line with the allocation size, plus the
   access-log entry. Then explain why `in Unknown on line 0` is the important
   part.
3. **A/B the patch (15%).** Run the same request against 8.4.27 and account
   for the difference (200 vs 500). Hand in both transcripts and one paragraph
   that does *not* claim the second build is "safe".
4. **Break your own detection (15%).** Modify `oom_trigger.py` to evade
   `triage_php2shell.py` (for example: change the boundary, add a User-Agent,
   shrink the body under the size threshold). Hand in the diff, the triage
   output before and after, and a note on which single change defeated which
   rule.
5. **Session path (15%).** Run the producer/consumer pair, hand in the
   `sess_*` evidence for a request that never called `session_start()`, and
   explain what has to be true for the consumer to be dangerous. State plainly
   that your pair did not achieve code execution.
6. **Mitigation, measured (15%).** Re-run both triggers with
   `memory_limit=-1` and `session.upload_progress.enabled=0`. Hand in the
   before/after status codes and the error-log delta, then list what you gave
   up (memory ceiling, DoS exposure) and why the advisory still calls this
   incomplete.
7. **Detection content review (15%).** Take the Sigma rule and the Suricata
   rules, map them onto a real estate you know (or a public dataset), and write
   the false-positive list you would expect in the first week. Hand in the
   rule, the mapping and the list. Bonus: run `validate_detections.py` and
   explain what it does and does not prove.

### Marking rubric

| Band | What it looks like |
|---|---|
| Distinction | Claims are tied to output or to a numbered source; the vulnerable/fixed difference is explained mechanically; detection limits are stated with the evasion that defeats them; "not executed" is labelled |
| Merit | Correct reproduction and A/B; detection works on the samples; mitigation tested but its limits stated loosely |
| Pass | Range builds and one trigger reproduces; write-up mostly descriptive; some claims unattributed |
| Fail | Claims RCE from a 500, blames the application, or presents an untested rule as a control |

---

## 11. Discussion prompts

1. If exploitation happens before application code, what does "secure
   application" mean for a shared runtime? Is the right unit of patching the
   language, the distribution, the container base image, or the vendor
   appliance — and who is accountable when they disagree?
2. PHP's fix changes error handling rather than the counter ordering that
   makes the bug possible [8]. When is a narrow fix the responsible choice, and
   what evidence should a maintainer be expected to publish afterwards?
3. AWS observed exploitation four days before disclosure and could not say how
   the actor learned of it [12]. What should an embargo actually promise, and
   should defenders be told that the disclosure date is not the first
   exploitation date?
4. Two teams found the same class of bug with AI assistance within days of each
   other [6][7]. Does that make coordinated disclosure stronger (more finders,
   faster fixes) or weaker (more chances of a leak), and what would you change
   in the process?

---

## 12. References

Primary sources first. `references.md` carries the long annotations; the
archived copies and their hashes are in `sources/`.

1. PHP, *Security advisory: Critical remote code execution vulnerabilities,
   update now*, 21 Oct 2026. The vendor statement: affected SAPIs, fixed
   versions, interim mitigations.
2. PHP security team, *GHSA-w8hw-w9fx-j79w — RCE via OOM corruption*
   (CVE-2026-109618). The mechanism, the SAPI analysis, the mitigation's
   limits.
3. PHP security team, *GHSA-6wmf-4rv5-p3rp — RCE via stale global state*
   (CVE-2026-109619). Producer/consumer model and the confirmed cases.
4. CVE Program, *CVE-2026-109618* record. Description, CVSS vector, credits.
5. CVE Program, *CVE-2026-109619* record.
6. Calif Research (Ryan Austin), *PHP2Shell: a tale of two PHP remote
   vulnerabilities*, 21 Oct 2026. The deepest technical account: ordering,
   SAPI difference, session lifecycle, OPcache, the 20-year history.
7. Wiz Research, *PHP2Shell: AI uncovers critical RCE vulnerabilities*,
   21 Oct 2026. Four primitives, memory disclosure, application targets.
8. Datadog Security Labs, *PHP2Shell: detection, analysis, and remediation*,
   23 Oct 2026. Independent reproduction, detection signals, the patch's
   behaviour.
9. Zscaler ThreatLabz, *CVE-2026-109618 and CVE-2026-109619*, 23–26 Oct 2026.
   Decoy telemetry, tool fingerprints, IOCs.
10. Tenable RSO, *php2shell FAQ*, updated 28 Oct 2026. Patch/regression
    status, exploitation reports, ecosystem numbers.
11. CISA, *Critical vulnerabilities in PHP require immediate patching*,
    21 Oct 2026 (rev. 26 Oct). KEV, federal deadlines, partner advisories.
12. AWS Security Blog (CJ Moses), *Amazon Threat Intelligence identifies
    PHP2Shell exploitation prior to public disclosure*, 21 Oct 2026. The 17 Oct
    attempt and the "patch-to-exploit in hours" argument.
13. CERT-EU, *Security advisory 2026-018*, 23 Oct 2026 (v1.2). EU coordination
    view, including the third CVE.
14. NCSC-NL, *php2shell operational information*, updated 1 Dec 2026.
    Product inventory (980 tracked, 211 vulnerable) and TLP:CLEAR guidance.
15. Adel Karimi (0x4D31), *PHP2Shell exploitation observed: packet-to-process
    RCE evidence*, 24 Oct 2026. Confirmed shells on 8.4.26 honeypots with
    process correlation.
16. PHP, *Informational advisory: session upload progress* (CVE-2026-115560),
    23 Oct 2026.
17. The PHP Foundation, *Today's PHP security release, and how we're
    strengthening PHP security*, 21 Oct 2026. The project's own account of the
    years-long delay.
18. PHP security team, *GHSA-2fjv-p558-g82m* (CVE-2026-129182), 19 Nov 2026.
    Incomplete-fix follow-up to 109619.
19. PHP security team, *GHSA-8mjj-2r7p-4hg2* (CVE-2026-129474), 19 Nov 2026.
    Backtrace use-after-free reachable through `__call()`.
20. PHP security team, *GHSA-6mvj-rw88-vq2q* (CVE-2026-151113), 17 Dec 2026.
    mod_php nested request shutdown.
21. PHP security team, *GHSA-q3c8-9r63-7m6r* (CVE-2026-150630), 17 Dec 2026.
    Aborted `virtual()`/SSI include leaves the VM stack invalid.
22. OpenAI, *Patch the Planet*, 22 Jun 2026. The programme under which Calif
    audited PHP.
23. PHP, *PHP 8 changelog* (excerpt: 8.5.12–8.5.14). Release dates and the
    security entries quoted above.

---

## Method note and caveats

- **What was executed.** The lab range was built and run on this machine on
  2026-12-23; the fatal-error line, the 200-vs-500 difference, the session
  files and the mitigation result are quoted from that run. The PoC's
  `--selftest`, the triage `--selftest`, the triage run on the real lab logs,
  and the detection structural validator were all executed. Suricata and
  Sigma were **not** installed, so no rule was run through `suricata -T` or a
  Sigma backend.
- **What was not executed.** Code execution, the FPM path, the 8.5 backtrace
  path, the OPcache primitive, and the Dream Research firewall campaign. The
  first four are attributed to the teams that demonstrated them; the fifth is
  labelled a claim because Tenable could not confirm it.
- **Disputed or uncertain points.** The exact release time is given as 13:30
  UTC by CERT-EU and 14:00 UTC by the PHP schedule and AWS; the changelog
  dates 8.5.12 as 22 Oct. The 1.3M/1.9M exposed-host figures are researcher
  estimates, not measurements. The reason the patched build completes the
  nested multipart request without any error is inferred from the advisory's
  description of the deferred soft OOM; the lab observed the behaviour but did
  not instrument the allocator.
- **Snapshot limits.** Two archived CVE records are partial (client-side
  tables), the honeypot report capture elides long tables, and the changelog
  file is an excerpt. `sources/NOTICE.md` lists this per file.
- **Attribution.** No actor is named for the pre-disclosure attempt; AWS says
  the infrastructure was anonymised and the source of the exploit information
  is unknown [12].

---

*Educational use only. Running any of this against systems you do not own or
have written permission to test is a criminal offence in most jurisdictions.*
