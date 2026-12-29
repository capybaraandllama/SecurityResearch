# References — annotated

Numbering matches `sources/index.csv`. Archived excerpts, retrieval dates and
SHA-256 values are there; this file says why each source is worth a student's
time and what it is weak on.

## Primary: the vendor and the CERTs

**[01] The React Team, "Critical Security Vulnerability in React Server
Components", 3 Dec 2025 (amended 11 Dec 2025 and 26 Jan 2026).**
The advisory. Fixes the discovery date (29 Nov), the four affected and three
patched versions, the framework list, and the sentence that widens the exposure
to any app with RSC at all. Read the amendments before teaching: the patched
Next.js table is now cumulative and includes the follow-on fixes, so a student
who upgrades to the version quoted in an older blog may still be exposed to the
December 11 CVEs.

**[02] React, GHSA-fv66-9v8q-g76r, 3 Dec 2025.**
Short, and the only place the CWE label (CWE-502 Deserialization of Untrusted
Data) is stated normatively. The scope-changed CVSS vector is what justifies the
10.0; useful for arguing about scoring with students.

**[03] CVE.org record CVE-2025-55182, CNA Meta Platforms, published 3 Dec 2025,
updated 11 Dec 2025.**
The one-sentence description every other source paraphrases. Worth reading
aloud: "pre-authentication", "unsafely deserializes", "Server Function
endpoints".

**[04] Canadian Centre for Cyber Security, alert AL25-018, 4 Dec 2025.**
The national view, and the source for two facts the rest of the pack muddles:
CVE-2025-66478 is a duplicate of CVE-2025-55182, and the three interim
mitigations are WAF, network restriction, or disable RSC. Also the shortest
useful read for a Canadian cohort, and it cites the Cyber Centre's own advisory
AV25-804 released the same day.

**[05] Vercel / Next.js, "Security Advisory: CVE-2025-66478", 3 Dec 2025, with
in-page updates on 6 Dec.**
Weak on mechanism (deliberately), strong on consequence: "no workaround", and the
6 December instruction to rotate secrets for anything unpatched at 4 December
13:00 PT. That instruction is the difference between an outage story and a
credential-compromise story, and it is why §8 puts rotation second and not last.

**[06] The React Team, "Denial of Service and Source Code Exposure in React
Server Components", 11 Dec 2025, updated 26 Jan 2026.**
The follow-ons: CVE-2025-55183 (source exposure, 5.3), CVE-2025-55184 and
CVE-2025-67779 (DoS, 7.5), plus CVE-2026-23864 added in January. The team's own
Log4Shell comparison is quoted rather than paraphrased in the case study.

## Vendor research and telemetry

**[07] Wiz, "React2Shell (CVE-2025-55182): everything you need to know".**
Where the nickname comes from, the default-configuration claim, and the first
in-the-wild narrative: victims from 5 December 06:00 UTC, credential harvesting,
base64-encoded AWS keys, a Sliver install. Vendor marketing around the edges;
the telemetry is specific enough to check.

**[08] Wiz, "React2Shell: technical deep-dive & in-the-wild exploitation".**
The best single technical read for a student. Contains the fileless
`/favicon.login.ico` backdoor (hook `http.Server.prototype.emit`, answer on a path
the app does not serve), the manual-RSC-server example that proves this is not a
Next.js bug, and the PoC breakdown with the `Function()` gadget. Its claim that
the exploit is "nearly invisible to standard log analysis" is exactly what the
detection lab is built to test.

**[09] AWS Security Blog, "China-nexus cyber threat groups rapidly exploit
React2Shell", 4 Dec 2025 (updated 12 and 29 Dec).**
Attribution to Earth Lamia and Jackpot Panda with a date-stamped IP table, a
network and host indicator list, and — the most useful paragraph in the whole
set for teaching — the observation that many public PoCs do not work because they
register `child_process` and friends in the server manifest. Attribute carefully:
AWS says attribution is difficult because the groups share anonymisation
infrastructure.

**[10] GreyNoise, "CVE-2025-55182 (React2Shell) opportunistic exploitation in the
wild", 5 Dec 2025, updated 8 Dec 2025 and 7 Jan 2026.**
The volume source. 362 IPs by 8 December, 8.1M sessions and 8,163 IPs by 7
January, 70k payloads, 700 JA4H and 340 JA4T fingerprints. Also names the
proof-of-execution arithmetic probe and the Assetnote user-agent, both used in
the lab's samples. Live document: re-read before each term.

**[11] GreyNoise, "Exploitation consolidates as two IPs generate majority of
attack traffic", 2 Feb 2026.**
What the campaign became: two sources at 56% of traffic, one delivering XMRig
from two staging IPs, the other opening reverse shells to port 12323. Also notes
a public Metasploit module, which changes who counts as a capable attacker.

**[12] Bitsight, "CVE-2025-55182: initial analysis of React2Shell exploitations",
18 Dec 2025.**
Calibration numbers for the detection lab: 68k honeypot requests by 9 December,
97% exploit attempts, ~7% carrying real payloads, 42 unique exploits across 60
ports (3000, 3001, 3002, 80, 8080). The ratio is the lesson: a noisy log is not
a compromised estate.

## Cited, not archived

**[13] defusedcyber, "React2Shell exploitation: a short summary of honeypot
activity", 7 Dec 2025.** Attack-path list (`/_next/data/` … `/`), Turnt C2
smuggling, file hashes, and the observation that React logs nothing.

**[14] Trend Micro, "CVE-2025-55182: React2Shell analysis".** States the
root-cause loop (`for (i in value) value.hasOwnProperty(i)`) and the four-stage
chain; corroborates Wiz on the `$B` blob handler.

**[15] OX Security, "React2Shell — going granular", 11 Dec 2025.** The clearest
step-by-step of the prototype-pollution walk (`$1:__proto__:then` → pollute
`then` → fake `resolved_model` → `_prefix` execution).

## Public exploit material

**[16] maple3142's gist.** The minimal payload, and the one that does *not* need
`__proto__` — the case study's reason for not relying on that string in
detection. **[17] `msanft/CVE-2025-55182` and the other GitHub reproductions**,
several of which, per AWS, do not work against real applications (exercise 7).

Referenced for instructor context. No exploit code beyond the lab's fixed-command
probe is included in this repository.
