# References — annotated

Numbering matches the inline citations in `README.md`. Archived copies, with
retrieval dates and SHA-256, are in `sources/`.

## Primary: the vendor and the researchers

**[1] PHP, "Security advisory: Critical remote code execution
vulnerabilities, update now", 21 Oct 2026.**
The authoritative short statement: which SAPIs are in scope, the four fixed
versions, source backports for 7.4–8.1, and the interim mitigations with their
explicit "not a complete mitigation" framing. Read this before any vendor
blog; everything else is commentary on it. Archived full text.

**[2] PHP security team, GHSA-w8hw-w9fx-j79w (CVE-2026-109618), 21 Oct 2026.**
The most useful document in the set for teaching. It states the invariant that
breaks, why `longjmp()` makes it unrecoverable, and then does something rare:
it grades its own SAPIs — mod_php confirmed exploitable, FPM "source analysis
supports susceptible" with no complete exploit, FrankenPHP "likely", LSAPI
"unvalidated". It also explains the fix (soft OOM at a safe point, `_exit(137)`
at a hard threshold) and why `RLIMIT_AS`/`RLIMIT_DATA` must not be used. Vendor
research, but the vendor is the maintainer and the claims are testable.

**[3] PHP security team, GHSA-6wmf-4rv5-p3rp (CVE-2026-109619), 21 Oct 2026.**
Frames the class rather than a single bug: a producer publishes request-owned
state, a consumer reads it before initialisation, and the two requests must
land on the same worker. Lists two confirmed consumers (INI diagnostics before
request initialisation; session upload progress) and is explicit that other
state families need a concrete producer/consumer pair to count. Its mitigation
section is the source of `fatal_error_backtraces=0` and
`session.upload_progress.enabled=0`.

**[4] CVE Program, CVE-2026-109618 record.**
The canonical description, CVSS v4.0 vector and credits. Useful for the exact
CWE set (416, 755, 824, 1325, 1419) — the mixture is itself the lesson: it is
not "a use-after-free", it is a family of incorrect-initialisation conditions.
Snapshot is partial (cve.org renders some tables client-side).

**[5] CVE Program, CVE-2026-109619 record.**
Same role for the second CVE. The description names the three mechanisms —
not reset, reset then repopulated, and reused before initialisation — which map
onto the three exploit cases in the advisory.

**[6] Calif Research (Ryan Austin / lcfr_hax), "PHP2Shell: a tale of two PHP
remote vulnerabilities", 21 Oct 2026.**
The technical centrepiece. Walks the exact ordering in
`_zend_hash_str_add_or_update_i`, shows both `mod_php` and FPM startup branches
with source excerpts, explains the empty-`filename` memory amplification, the
unserialiser producer/consumer, the OPcache type confusion, and the 2004/2020/
2024 history including bug #78876. Written by the researcher who found it, with
source line references, so claims can be checked against php-src. Treat the
AI-assisted discovery narrative as the author's account.

**[7] Wiz Research, "PHP2Shell: AI uncovers critical RCE vulnerabilities
affecting 70% of the Internet", 21 Oct 2026.**
A second independent discovery, reported separately. Its value is the four
concrete primitives (upload-progress unserialiser UAF, memory disclosure via
`PHPSESSID`, fatal-backtrace UAF, OPcache type confusion) and the demonstration
that application-level authentication is irrelevant because PHP processes the
request first. The 70% figure is a marketing restatement of W3Techs' 69.3%;
use the latter. Vendor research with a product to sell, and clearly labelled as
such here.

**[17] The PHP Foundation, "Today's PHP security release, and how we're
strengthening PHP security", 21 Oct 2026.**
The maintainers' own post-mortem: the 2024 OSTIF/Quarkslab audit, the theorised
but unexploited OOM issue, the competing fix approaches, and the admission that
"the delay was a structural failure". Essential for the discussion prompt about
what a maintainer owes after a narrow fix; also the source for the timeline
entries about the fix stalling and restarting.

## Government and CERT

**[11] CISA, "Critical vulnerabilities in PHP require immediate patching",
21 Oct 2026, revised 26 Oct.**
The KEV listing (26 Oct, remediation due 29 Oct for FCEB), the "take offline if
you cannot patch" line, and links to NSA, NCSC-UK, ASD/ACSC, NCSC-NL, NCSC-NZ
and the Canadian Centre advisories. Authoritative for the federal timeline,
not for technical detail.

**[13] CERT-EU, Security Advisory 2026-018, 23 Oct 2026 (v1.2).**
The EU coordination view. Notable for two things: it dates the release at
13:30 UTC on 21 Oct (PHP's schedule said 14:00), and v1.2 adds the third
vulnerability, CVE-2026-115560, with the judgement that it affects only
unusually configured applications.

**[14] NCSC-NL, `php2shell` repository, software list updated 1 Dec 2026.
TLP:CLEAR.**
Operational rather than analytical: 980 products tracked, 211 vulnerable, 222
fixed, 240 runtime-dependent. The best available evidence that this is not only
a website problem — appliances, panels and management interfaces embed PHP.
Also carries the pragmatic recommendation to keep upload progress disabled
until the regular release containing the 115560 fix.

**[12] AWS Security Blog (CJ Moses), "Amazon Threat Intelligence identifies
PHP2Shell exploitation prior to public disclosure in MadPot", 21 Oct 2026.**
The single most important non-vendor source for the timeline: an exploitation
attempt on 17 Oct, four days before disclosure, from anonymised infrastructure,
with the honest statement that it is "unclear how the actor acquired exploit
information". Also the clearest articulation of the shrinking patch-to-exploit
interval, and six source IPs that are explicitly shared infrastructure.

## Analysis, telemetry and tooling

**[8] Datadog Security Labs, "PHP2Shell: detection, analysis, and
remediation", 23 Oct 2026.**
The best detection-oriented source. Independently reproduced 109618 on 8.5.11
with mod_php, documented the three-stage exploit, and — crucially — noted that
the hash-table ordering is *unchanged* in 8.5.12, so the fix is in error
handling, not in the insert. Its detection section supplies the layer model
this case study uses (request / error log / process), the exact fatal-error
format, the `AH00052` crash line, and the warning that a refined exploit
returns 200 and keeps the worker alive. Vendor research, but with reproducible
artefacts.

**[9] Zscaler ThreatLabz, "CVE-2026-109618 and CVE-2026-109619: PHP vulnerable
to unauthenticated RCE attacks", 23 Oct (updated 26 Oct) 2026.**
The telemetry source: 1,156 attempts, 156 unique IPs, 70 organisations in 48
hours from a decoy mesh, plus tool fingerprints (ShellFlow boundary, Neo
Scanner `--NeoMM2026`, Nuclei templates) and the object-injection filename
`x|O:8:"stdClass":0:{}`. Its own caveat is worth teaching: a boundary string is
trivially changed, so it identifies an unmodified tool, not an actor. The
attack-chain figure is "notional", i.e. reconstructed, and is presented as such.

**[10] Tenable Research Special Operations, "php2shell FAQ", published
21 Oct, updated 28 Oct 2026.**
The best single secondary source for the ecosystem story: the CVE leak and the
moved release date, the PHP Foundation's account, the 8.4.27/8.5.12 SimpleXML
regression (GH-24488), Trail of Bits' confirmation of exploits across 8.2–8.5,
Adel Karimi's honeypot confirmation, the Dream Research firewall chain (with
the explicit "Tenable has not independently confirmed"), Cloudflare's WAF
stopgap, the KEV date, and the restart-your-workers point from Google Cloud.
Long, dated change log, so revisions are visible.

**[15] Adel Karimi (0x4D31), "PHP2Shell exploitation observed: packet-to-process
RCE evidence", 24 Oct 2026.**
Ground truth for "it really works in the wild": three honeypots on 8.4.26,
35 confirmed shell events, joined packet-to-process with Tetragon, including
`apache2 → /bin/sh → curl/wget` chains and a `tcp_connect` to the actor. Also
honest about its limits: single-worker mod_php setups chosen to favour the
exploit, so "not a measure of how reliably the exploit works elsewhere".
Archived capture is partial (GitHub elides long tables).

**[16] PHP, "Informational advisory: session upload progress"
(CVE-2026-115560), 23 Oct 2026.**
A different bug that shares the feature: a serializer mismatch when an
application sets `php_binary`/`php_serialize` and then switches to `php` at
runtime before `session_start()`. PHP judged it unlikely and handled it in the
regular cycle, recommending `session.upload_progress.enabled=0` meanwhile. Worth
teaching as a contrast in disclosure handling.

## The follow-on variants

**[18] GHSA-2fjv-p558-g82m (CVE-2026-129182), 19 Nov 2026.**
An incomplete fix: 8.5.12 cleared `last_fatal_error_backtrace` at executor
shutdown, but restoring INI settings (a failing `max_memory_limit` restore, or a
`zlib.output_compression` conflict) can raise a fatal that repopulates it — the
exact pattern the original advisory described, surviving the patch.

**[19] GHSA-8mjj-2r7p-4hg2 (CVE-2026-129474), 19 Nov 2026.**
A backtrace use-after-free reachable through `__call()`/`__callStatic()`, with
demonstrated RCE when `fatal_error_backtraces=1` and
`zend.exception_ignore_args=0`. Included because it shows the class is not
confined to the hash table or the session module.

**[20] GHSA-6mvj-rw88-vq2q (CVE-2026-151113), 17 Dec 2026.**
mod_php starts and shuts down a second PHP request while the first is active
during an internal redirect; the nested shutdown frees state the first request
still uses. Demonstrated with a malformed multipart request plus an
`ErrorDocument 400`. Same family, different reachability.

**[21] GHSA-q3c8-9r63-7m6r (CVE-2026-150630), 17 Dec 2026.**
An aborted `virtual()`/SSI include leaves shared variables and the VM stack
invalid, and the parent script keeps executing. Memory corruption, disclosure
or RCE depending on the application.

## Context

**[22] OpenAI, "Patch the Planet: a Daybreak initiative to support open source
maintainers", 22 Jun 2026.**
Programme announcement, not a technical source. Included because the Calif
write-up names it as the route into the PHP audit, and because it frames the
AI-discovery debate that the case study's discussion prompt rests on.

**[23] PHP, PHP 8 changelog, excerpt of 8.5.12, 8.5.13, 8.5.14.**
Used only for release dates and for the security entries quoted in the
timeline: the GHSA pairs fixed in 8.5.12, 8.5.13 and 8.5.14, and the adjacent
CGI out-of-bounds fix (CVE-2026-129538) that shipped alongside. The archived
file is deliberately an excerpt — the security head of each section.

---

## What is not in this list

- **No leak-site or forum material.** Nothing in this case needed it.
- **No exploit code.** Public PoCs exist (the honeypot report links one); none
  is archived here, because the lab teaches the trigger, and shipping weaponised
  code in a course repository invites the wrong use.
- **No unverified aggregator summaries.** Where a fact came from an aggregator,
  it was traced to the primary and cited there.
