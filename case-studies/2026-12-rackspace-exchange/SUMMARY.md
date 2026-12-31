# The Rackspace Hosted Exchange incident, December 2022 – January 2023

**Cited summary — step one of a case study.** What happened, on the public record, with the
timeline and the assessment of what kind of teaching item it will support. The claims are
numbered to `references.md`, whose numbers are the file numbers in `sources/`; the machine-readable
version of the sequence is `timeline.csv`. Nothing here is a lab yet.

*Last research pass: 2026-12-31.*

---

## 1. What happened

On 2 December 2022 Rackspace Technology powered down and disconnected its Hosted Exchange
environment — a managed Microsoft Exchange service for small and medium businesses — after
detecting suspicious activity in it, and customers lost email with no estimate of when it would
return [1][4]. The company confirmed within a day that this was a security incident [1], and on
6 December that it was a ransomware incident [1][4][10]. It never rebuilt the service: on
5 January 2023, the day the forensic investigation concluded, Rackspace stated that Hosted
Exchange "will not be rebuilt as a go-forward service offering", and customers were moved to
Microsoft 365 [1].

The actor was Play, and Rackspace attributed initial access to "a previously unknown security
exploit ... associated with CVE-2022-41080" [1] — an Exchange elevation-of-privilege flaw that
CrowdStrike had already analysed, in Play intrusions it was investigating elsewhere, as one half of
a chain it named OWASSRF [8][9].

The incident is small in dollars for Rackspace (Hosted Exchange was about 1% of annual revenue
[5][6]) and large for its customers: nearly 30,000 of them, of whom 27 had a mailbox file accessed
by the actor [1][11]. The company's year-end filing records a **$129.3 million goodwill impairment**
in the reporting unit that held the business, attributed to the market-capitalisation decline that
followed the incident, and several lawsuits [6][15].

## 2. The entry path, and what the public record actually establishes

Two sources describe the technique, and both are vendor research rather than vendor disclosure:

- **CrowdStrike** [8], engaged by Rackspace, describes an SSRF reached through Outlook Web Access
  rather than through Autodiscover — hence "OWA SSRF" — which bypassed the URL-rewrite mitigations
  Microsoft had published for ProxyNotShell, and which reached the Exchange Remote PowerShell
  backend. It reports the discovery came out of "several Play ransomware intrusions" it was
  investigating.
- **Unit 42** [9] describes the same two-step method and dates CrowdStrike's publication to
  20 December 2022.

Three facts from that analysis matter for teaching, and all three are checkable:

1. **The patch was already out.** CrowdStrike could not replicate the exploit against a server
   carrying Microsoft's **8 November 2022** Exchange updates (KB5019758) [8][9]. The attack landed
   three and a half weeks after the fix existed.
2. **The vulnerability's public score was underwhelming for what it did.** CVE-2022-41080 is
   recorded as an elevation of privilege; Microsoft scored it **8.8** on the assumption that the
   attacker holds a low-privileged account (`PR:L`), while NVD's later assessment scores it **9.8**
   with no privileges required (`PR:N`) [13]. The same record is on CISA's KEV list [13].
3. **The mitigations were not the fix.** The ProxyNotShell URL-rewrite rules, which many
   organisations treated as a stopping point while waiting to patch, did not stop this chain [8].

**What is not established.** Whether Rackspace's Exchange environment had the November patch is not
public: the company has never said so, its filings describe the incident without it, and the
statement that the exploit was "previously unknown" [1] is not the same claim as "we were patched".
A case study must hold that open — and it is the first question a student will ask.

## 3. The response arc

Read as a sequence of decisions rather than a sequence of updates, the incident has five phases:

| Phase | When | What was decided |
|---|---|---|
| Detect and stop | 2 Dec, 02:49 EST onward [1] | Disconnect the whole environment rather than keep it running while triaging. Email stops for every customer in the product at once. |
| Bridge | 2 Dec, 20:19 EST [1] | Offer every customer free Microsoft 365 Exchange Plan 1 licences, and mail forwarding, rather than wait for a restore. |
| Migrate | 5–14 Dec [1] | Partner with Microsoft's Fast Track team; the migration becomes the recovery path, and "back on email" starts to mean "moved", not "restored". |
| Recover data | 14 Dec – 21 Dec [1] | Rebuild servers in a clean environment with CrowdStrike's Falcon installed, extract PST files, hand them to customers through the portal. |
| Discontinue | 5 Jan 2023 [1] | Close the forensic investigation, name the actor and the entry point, tell the 27 customers whose PSTs were accessed, and end the service. |

The two facts that carry the lesson are both in that table: the environment was **disconnected inside
the first day** and the product was **not restored at all**, ever. "Contained" (9 December [5]) and
"recovered" are different claims a month apart, and the company made both.

## 4. Impact, in the company's own numbers

| Quantity | Value | Source |
|---|---|---|
| Hosted Exchange customers at the time | nearly 30,000 | [1] |
| Customers whose PST file the actor accessed | 27 | [1][11] |
| Share of Rackspace's total annual revenue | approximately 1% | [5][6] |
| Annual revenue of the business, as first described | approximately $30 million | [2][4] |
| Goodwill impairment in the Apps & Cross Platform unit, FY2022 | $129.3 million | [6] |
| Litigation | class action filed 5 Dec 2022, W.D. Tex. 5:22-cv-01296; "several lawsuits" by the 10-K | [15][6] |

Two cautions on those figures. The impairment is not "the cost of the incident": it is an
accounting write-down of goodwill after the share price fell, and the same filing separately
records a **$405.2 million** impairment in a different unit which must not be added to it [6]. And
"27 customers" is the company's own count, arrived at by its own forensic firm, reported as "no
evidence that the threat actor actually viewed, obtained, misused, or disseminated" the data [1] —
a claim the class action had already been filed before [15], and one that only the company and its
firm can see the evidence for.

## 5. What is disputed, unresolved, or only claimed

- **Patch state.** Unanswered publicly (§2).
- **"Zero-day".** Rackspace's word for the exploit is "previously unknown" [1]; Microsoft had
  disclosed and fixed CVE-2022-41080 on 8 November 2022 [8][13]. Both statements can be true at
  once — an unknown chain built from a known, patched vulnerability — and the difference is the
  whole lesson about CVSS scores and about patch windows.
- **Root cause, version 1 and version 2.** On 2–14 December the working public explanation in the
  trade press was ProxyNotShell; on 5 January Rackspace stated "definitively" that this was "not
  accurate" [1]. Both statements are in the archive, and a study should show the correction rather
  than only its result.
- **How many customers were actually affected.** "More than two-thirds ... back on email" by
  9 December [1] counts migrations, not restores; nobody has published how many customers never
  migrated or left.
- **Whether a ransom was paid.** The FAQ of 7 December declines to say [1], and no later public
  statement answers it.
- **The Play leak site.** No claim by the actor about Rackspace is established in the sources held
  here. Nothing in this study asserts one.

## 6. The public record is already decaying

Both of Rackspace's own incident pages — the landing page launched on 13 December 2022 and the data
recovery resources page the status thread pointed customers at — return **HTTP 404** as of
2026-12-31 [3][16]. What survives is the status thread (34 timestamped entries [1]), two 8-Ks and a
10-K [4][5][6], the forensic firm's analysis [8], the government's profile of the actor [7], and
reporting [10]–[12][14]. That is why the sources are archived and zipped with this summary rather
than linked.

## 7. What kind of case study this supports

**Recommendation: a two-sided decision exercise (tabletop or wargame) with a detection pack
attached. Not an exploit lab.**

The reasons are specific to what this incident has and lacks:

- **There is no bug left to run.** The chain is patched, the product is gone, and standing up a
  vulnerable Exchange server to replay OWASSRF would teach the exploit rather than the incident —
  and it is a Microsoft product lab, not a two-hour one. The technical content that *is* teachable
  runs the other way round: recognising the chain in IIS and Remote PowerShell logs, which
  CrowdStrike documents and which needs no vulnerable host to practise [8].
- **The evidence is a record of decisions, not of packets.** 34 dated announcements, two 8-Ks and a
  10-K give a minute-by-minute account of what a company chose to say and when — including a
  correction, a refusal to answer about ransom, and a decision to end a product. That is a
  decision exercise's raw material, and it is unusually complete.
- **The decisions have prices, and the prices are public.** Disconnecting costs every customer's
  email; migrating costs Rackspace the licences it gave away free and costs each customer a DNS
  change and a re-setup before mail flows again [1]; rebuilding costs a data-recovery workstream
  [1]; discontinuing costs the business line and books a $129.3 million impairment [6]. A wargame
  can bill every one of those.
- **It has the two failure modes a class needs to feel.** "We were contained" on 9 December versus
  "we are not rebuilding it" on 5 January [1][5] is the difference between incident response and
  business response, and "1% of revenue" [5] is the sentence that tells a room the business case
  for a service is not the outage cost.

**What the study would contain, if it goes ahead**

1. `lab/` — Red/Blue/White game: the defender cell owns the Hosted Exchange environment and must
   decide, round by round, whether to keep the service up, migrate, rebuild or discontinue, with
   each action priced in hours and in customer email. The attacker cell plays Play's published
   playbook [7] against the initial-access timeline. The fictionalised organisation is a managed
   service provider, so the outcome is not known in advance; the answer key maps each inject back
   to [1], [5] and [8].
2. `lab/detection/` — a pack for OWASSRF: Exchange IIS log fields, the Remote PowerShell HTTP log
   path and the `cafeReqId` correlation [8], a Sigma rule for the process lineage, and a sample log
   set. Triage script tested on both the sample and a synthetic log.
3. Detection exercises built on the timeline in §3: given the 34 announcements, place the moment a
   careful defender would have known, and justify it.
4. Discussion: the patch-state question (§5), the CVSS 8.8 versus 9.8 gap (§2), and whether
   "contained by disconnecting" is a success or a failure of resilience.

**Alternatives, and why they are weaker here.** An *exploit lab* would need a vulnerable Exchange
build and would teach OWASSRF rather than this incident. A *data exercise* over the filings is
possible — the two impairments and the 1%-of-revenue framing make a decent accounting read — but it
would carry none of the incident's operational tension. A *plain reading* would waste the best
artefact in the set: 34 dated announcements in the victim's own words.

## 8. Open questions for the instructor

1. Is the two-cell wargame the right size for the module, or should the first version be a
   single-cell tabletop (defender only) built from the same record?
2. Should the study name Rackspace's customers where public reporting does, or keep every victim
   anonymous beyond the company's own 27? The current draft names nobody but the company.
3. The Play chapter needs its own sourcing pass — [7] is a 2025 revision and the group's activity
   changed after 2022. Is the actor a side note here, or a second case study?

---

*Educational use only. Nothing in this study is a live target; the vulnerability described is
patched and the service described no longer exists.*
