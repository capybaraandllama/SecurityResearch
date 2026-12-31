# References — Rackspace Hosted Exchange ransomware incident

Annotated bibliography for `SUMMARY.md`. The numbers match the file numbers in
`sources/index.csv`, so `[1]` is `sources/01-rackspace-status-hosted-exchange.md`.
Each entry says what the source is, what it is used for, and how far it can be
trusted.

**The hierarchy used here.** The company's own dated announcements and its filings
under securities law come first: they are on the record, they carry consequences for
being wrong, and they are the only statements that will ever exist from the defender's
side. A vendor researcher's analysis comes next, because it is the only technical
account and it was done under contract to the victim. Contemporaneous reporting comes
last and is used for corroboration and for what the company would not say. Everything
that only the plaintiff or the attacker asserts is labelled where it is cited.

---

**[1] Rackspace Email & Apps system status — "Hosted Exchange Disruption"**
*Rackspace Technology, 2022-12-02 to 2023-01-05, 34 entries.*

The primary record of the incident: 34 timestamped customer-facing updates, from
"we are investigating an issue that is affecting our Hosted Exchange environments" at
02:49 EST on 2 December to the 5 January 2023 statement that closes the thread. This
is where the arc is legible — a connectivity problem becomes a security incident
becomes ransomware becomes a service that will not be rebuilt — and it is the only
source that carries the company's own words at each step. **How to use it:** quote it
for what was said and when, and treat a later entry that revises an earlier one as two
facts, not one. It is a live page: every entry can be edited after posting, which is
why it is archived here.

**[2] Rackspace Technology Hosted Exchange Environment Update**
*Rackspace Technology investor relations, 2022-12-06.*

The press release issued the same day as the first 8-K. It confirms the ransomware
incident, states that the company isolated the environment on detection, that other
products were unaffected, and puts the affected business at "approximately $30 million
of annual revenue in the Apps & Cross Platform segment". **Reliability:** high for the
company's own position on the day; it is a public statement, not an independent
finding, and it says nothing about cause.

**[3] Rackspace data recovery resources page — NOT ARCHIVED, HTTP 404**
*2026-12-31.*

The customer-facing recovery page that the status thread linked to from 13 December
2022. It returned 404 at retrieval, so nothing is archived and nothing in this study
depends on it. Recorded so that the gap is visible rather than silent.

**[4] Form 8-K, filed December 2022 (first)**
*US Securities and Exchange Commission, EDGAR, Rackspace Technology Inc.*

The Item 8.01 disclosure that a ransomware incident had caused service disruptions,
that a "leading cyber defense firm" had been engaged, and that the incident "has caused
and may continue to cause an interruption in its Hosted Exchange business". **Use it
for:** the fact and date of the disclosure, and the language a public company chooses
under securities law. The forward-looking-statement caveats are part of the document
and belong in any quotation of it.

**[5] Form 8-K, filed December 2022 (second)**
*US Securities and Exchange Commission, EDGAR, Rackspace Technology Inc.*

The 9 December update, and the most quotable of the filings: it names CrowdStrike, puts
Hosted Exchange at "approximately 1% of Rackspace's total annual revenue", says the
company "maintains cybersecurity insurance commensurate with the size of its business",
and carries the Chief Product Officer's statement that incident-response protocols "led
to the quick containment of the ransomware attack". **Use it for:** the size of the
business, the insurance position, and the company's own framing of its response — which
is a claim about process, and is exactly the kind of claim a case study should test
against the timeline rather than repeat.

**[6] Form 10-K for the fiscal year ended 31 December 2022**
*US Securities and Exchange Commission, EDGAR, Rackspace Technology Inc.*

The annual report, filed after the incident. It records the incident among the
company's cyber risk factors, states that Hosted Exchange was approximately 1% of total
annual revenue, notes that the company "is named in several lawsuits in connection with"
the incident, and — the number that matters most — records a **$129.3 million goodwill
impairment** in the Apps & Cross Platform reporting unit after the fourth-quarter
decline in market capitalisation that followed the incident. **Reliability:** this is
audited-adjacent financial reporting with personal liability attached, so it is the
strongest number in the study. **Careful:** the same filing records a separate $405.2
million impairment for the Multicloud Services unit; the two figures are not the cost of
the incident and must not be added together or quoted as one.

**[7] #StopRansomware: Play Ransomware (AA23-352A)**
*CISA with the FBI and international partners, published 2023-12-18, last revised 2025-06-04.*

The government profile of the actor named by Rackspace: activity since June 2022, a
double-extortion model, a Windows and an ESXi variant, the tooling (WinRAR, WinSCP,
Plink, AnyDesk) and a mapped ATT&CK table. **Use it for:** what Play is and what it
does, in a form that is not a vendor's marketing. **Limits:** it is a living document —
the snapshot is the June 2025 revision, and its "approximately 900 affected entities"
figure is dated "as of May 2025" — so quote it with that date attached, not as a
statement about 2022.

**[8] OWASSRF: CrowdStrike Identifies New Exploit Method for Exchange Bypassing
ProxyNotShell Mitigations**
*CrowdStrike, December 2022.*

The technical account of the entry path Rackspace later named: an Exchange SSRF reached
through Outlook Web Access rather than Autodiscover, bypassing Microsoft's ProxyNotShell
URL-rewrite mitigations, reaching the Remote PowerShell backend. It also records that
the discovery came out of "several Play ransomware intrusions", that the exploit worked
against servers without the **8 November 2022** Exchange patch (KB5019758) and could
not be replicated against servers that had it, and which logs on the Exchange host see
the activity. **Reliability:** the author was engaged by the victim, the analysis is
concrete and reproducible, and it is still vendor research — attribute it by name.

**[9] Threat Brief: OWASSRF Vulnerability Exploitation**
*Palo Alto Networks Unit 42, December 2022.*

An independent vendor's analysis of the same exploit method, used here for
corroboration rather than for new facts. Where [8] and [9] agree, the mechanism is safe
to teach; where only one of them says something, the study attributes it.

**[10] Rackspace confirms outage was caused by ransomware attack**
*BleepingComputer, 2022-12-06.*

Contemporaneous reporting that turns the company's 6 December statement into a news
record. **Use it for:** timing and public reception, and as a second copy of the
company's wording if the status page is ever re-edited.

**[11] Rackspace: Customer email data accessed in ransomware attack**
*BleepingComputer, January 2023.*

Reporting on the 5 January disclosure that the actor had accessed a PST file belonging
to 27 customers. **Use it for:** the fact that the number reached the public through
reporting as well as through the status page. The number itself is quoted from [1].

**[12] Rackspace identifies ransomware threat actor behind December attack via Exchange**
*Cybersecurity Dive, January 2023.*

Reporting that names Play and the Chief Security Officer's statement linking the attack
to an exploit "associated with CVE-2022-41080". **Use it for:** the attribution as the
company gave it, and for the executive voice. Secondary: the underlying statement is
in [1].

**[13] CVE-2022-41080 — NVD record**
*NIST National Vulnerability Database, published 2022-11-09, record updated 2026-08-10.*

The machine-readable record, rendered to text with **both** CVSS metrics kept and the
source of each named: Microsoft scored the vulnerability **8.8** (attacker needs a
low-privileged account: `PR:L`), NVD later scored it **9.8** (`PR:N`, no privileges
required). That gap is the teaching point of the record — a vendor scoring a link in a
chain as if it were the whole chain — and it is only visible if both numbers are kept.
The record also lists the CISA KEV entry.

**[14] Rackspace confirms Play ransomware was behind recent cyberattack**
*BleepingComputer, January 2023.*

Reporting that the OWASSRF exploit was found on Rackspace's network and that Play was
behind the December attack. Used as corroboration of [1] and [12].

**[15] Stephenson et al. v. Rackspace Technology, Inc. — class action complaint**
*US District Court, Western District of Texas, Case 5:22-cv-01296, filed 2022-12-05.*

Filed three days after the outage began, on behalf of customers, alleging negligence,
breach of confidence, breach of implied contract, breach of the implied covenant of
good faith and fair dealing, and deceptive trade practices under the Texas DTPA.
**How to use it:** as evidence that the legal track started before the forensic
investigation ended — a fact about incentives, not about the attack. **Not** as evidence
that any of it is true: a complaint is one side's pleading, filed before the facts were
known, and the study labels every use of it as an allegation.

**[16] Rackspace's incident landing pages — no longer served**
*Checked 2026-12-31.*

Both of the company's own incident pages returned 404 on the retrieval date. Not a
source: a record that the vendor's public account of the incident now survives only in
the status thread, the filings and third-party reporting.

---

## What is not in this reference list, and why

- **Play's leak-site claim about Rackspace.** Not established in any source held here.
  A study that wants it must archive the actor's page itself, with its own reliability
  caveat; until then the attribution rests on [1], [12] and [14].
- **Microsoft's own advisory text for CVE-2022-41080.** The MSRC update-guide page is a
  client-side application and did not yield a stable text capture; the NVD record [13]
  carries Microsoft's score and the CVE's dates in machine-readable form, which is what
  the study needs.
- **Any Rackspace statement about patch state.** None exists in public. The question of
  whether the Exchange environment had the 8 November 2022 patch is open, and
  `SUMMARY.md` treats it as open.
