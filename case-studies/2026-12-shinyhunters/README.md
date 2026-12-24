# ShinyHunters: a breach brand that outlived its founders

**Course case study — 4th year undergraduate security module**
Module fit: cybercrime economics, threat-actor analysis, incident response, detection engineering
Lab time: 3 hours (tabletop) + 2 hours (detection and claim-verification exercises)
Last research pass: 23 December 2026 · sources archived in [`sources/`](sources/) ([zip](sources/shinyhunters-sources-2026-12-23.zip))

---

## 1. At a glance

| | |
|---|---|
| Name | ShinyHunters (also "Shiny", "ShinyCorp"; extortion arm tracked as **UNC6240**) |
| Type | Financially motivated data-theft and extortion **brand**, not a fixed gang [3] |
| Active since | January 2020 (some sources place formation in 2019) [1][3] |
| Core geography | France; later a decentralised, international affiliate network [1][3] |
| Current form (2026) | Operates inside **Scattered Lapsus$ Hunters** (SLSH), with intrusion clusters tracked as UNC6040, UNC6661, UNC6671 and the extortion arm UNC6240 [3] |
| Signature | Steal data, then monetise by sale and/or extortion; increasingly via SaaS token abuse rather than exploits [3][4] |
| Notable victims (claimed/confirmed) | Tokopedia, Wattpad, AT&T, Ticketmaster, Santander, Qantas, Allianz Life, Google, Cisco, Adidas, Canvas/Instructure, Oracle PeopleSoft customers [3][6][9] |
| Legal status (Dec 2026) | Two alleged founders indicted in the US and held in France; alleged 2025–26 leader in Dutch custody facing murder-for-hire charges; one member sentenced in the US in 2024 [1][2][13] |
| Scale of harm | >60 companies breached 2020–21; $6M+ loss estimated by the sentencing court; $6.9M+ in alleged extortion payments 2023–25 [1][13] |

The one-sentence version for students: **the arrests keep landing, and the brand
keeps operating** — because "ShinyHunters" became a franchise with shared
infrastructure, a data-leak site, and a business model that any competent
affiliate can plug into.

---

## 2. Why this case is worth teaching

1. **It is a business-model case, not a bug case.** There is no CVE at the
   centre; there is a supply chain of access brokers, data thieves, forum
   operators and extortionists. Students have to reason about incentives,
   not just payloads.
2. **Attribution is genuinely contested.** Google tracks the intrusion
   clusters (UNC6040, UNC6661, UNC6671), the extortion arm (UNC6240) and a
   separate supply-chain campaign (UNC6395) as different things; the actors
   themselves deny the merger [3][4]. Teaching students to hold
   "the brand did X" and "these people did X" apart is the point.
3. **Court documents are a primary source.** The 2021, 2024 and 2026 filings
   describe the group's economics in unusually concrete terms: 60+ victims,
   a dataset sold 13 times for $5,000 each, ransoms of $425,000, extortion
   "as a service", and deliberate continuity planning for arrest [1][3][13].
4. **The defensive lesson is unglamorous and testable.** Weak or absent MFA,
   OAuth consent phishing, and unpatched internet-facing middleware — three
   controls, three campaigns.
5. **The violence is part of the story.** Harassment, swatting and an alleged
   murder-for-hire plot against a researcher are not peripheral colour; they
   change how victim organisations handle comms and how researchers protect
   themselves [2][8].

---

## 3. How the group is formed

### 3.1 Lineage

ShinyHunters did not appear from nothing. Sekoia traces continuity of
**personnel** from two earlier collectives [3]:

* **TheDarkOverlord** (~2016) — extortion-first, victims included Disney,
  Netflix and school districts.
* **GnosticPlayers** (2018–19) — credential-stuffing against developer GitHub
  accounts, close to a billion records sold from services such as
  MyFitnessPal.

Researcher Vinny Troia's 2020 work credits **Nassim Benhaddou ("Prosox")** —
an associate of GnosticPlayers member **Gabriel Kimiaie-Asadi Bildstein
("Kuroi")** — with later forming ShinyHunters. Both men deny ever belonging to
ShinyHunters, even though Bildstein was named in the 2021 US indictment [3].
The DOJ's own framing is simpler: by January 2020 a financially motivated
group based in France had formed the group and was selling stolen data on
RaidForums [1].

**Teaching point:** the lineage claim rests on researcher attribution plus
some admissions about the earlier group, not on a confession about
ShinyHunters. Label it accordingly — this is exactly the kind of claim
students should learn to hedge.

### 3.2 The name

"Shiny hunters" are Pokémon players who grind for rare colour variants; the
group's early avatar was a shiny **Umbreon** [3]. The same avatar later
appeared as the handle of the Dutch suspect arrested in 2026 ("Umbreon"),
which is either continuity or coincidence — the reporting does not settle
it [2][3].

### 3.3 Structure: from crew to franchise

| Period | Structure | Evidence |
|---|---|---|
| 2020–21 | Small French crew; steal, sell on RaidForums, dump leftovers for reputation | 3 co-defendants charged; 60+ victims [1][12][13] |
| 2022–23 | Forum operators: BreachForums v2 after RaidForums seizure; the name becomes an administrator handle as well as a crew | Baphomet handover, June 2023 [3] |
| 2024 | **Brand and broker**: the people hacking Snowflake (UNC5537) were not the historic core; ShinyHunters provided the megaphone, the leak site and the sales channel | Sekoia's explicit caveat [3] |
| 2025 | **Merger**: Scattered Spider (initial access), Lapsus$ (amplification, insider recruitment) and ShinyHunters (exfiltration, extortion, DLS) combine as SLSH | Division of labour published by Sekoia [3] |
| 2026 | **Decentralised network** with named clusters, a RaaS offering ("shinysp1d3r") in development, and continuity after each arrest | UNC6661/UNC6671/UNC6240 [3][7] |

The 2026 US indictment adds a detail that explains the resilience better than
any org chart: El Mainy **shared access to the ShinyHunters accounts** so that
if he were arrested, others could step in — specifically so that investigators
would doubt they had the right person [1]. The brand was designed to be
transferable.

### 3.4 Recruitment and the affiliate model

* **Forum as hiring hall.** The pair operated BreachForums from June 2023 to
  June 2025 (the v2 instance was seized in May 2024 and relaunched), and DOJ
  records **292,000 members** by March 2025 — among the largest
  English-language hacking forums [1][3].
* **Extortion as a service.** El Mainy allegedly handled extortion for hacks
  performed by others, and sometimes told victims the data came from
  ShinyHunters when it had not, to burnish the brand [1].
* **Insider recruitment.** The Coinbase case (support contractors bribed) is
  the cleanest documented example of the playbook [3].
* **Freelancers.** Sekoia describes a network of groups paying freelancers to
  steal data on the brand's behalf [3], and Krebs quotes researchers describing
  the same drift from "tight-knit crew" to "decentralised network" [2].

### 3.5 What the crackdowns reveal

* **2021:** three indicted (Raoult, Bildstein, El Ahmadi). Only Raoult was
  extradited; the others were never prosecuted in the US [2][12].
* **June 2025:** French BL2C arrested four suspects behind the handles
  "YuroSH", "Hollow", "Noct" and "Depressed", tied to BreachForums
  administration and French victims including Boulanger, SFR, France Travail
  and the FFF [3].
* **June 2025:** the group's own Telegram account published the booking photos
  and personal details of El Mainy and Lenoir — infighting, not law
  enforcement, did the doxxing [2].
* **September 2026:** the alleged leader of the 2025–26 incarnation was
  arrested in the Netherlands; within days a teenage operator ("Rey", Amman)
  took over the brand and claimed the FBI jobs-site breach [2][11].
* **December 2026:** the US indictment against El Mainy and Lenoir was
  unsealed; both remain in French custody [1].

**The pattern:** each arrest removes a person, not the brand. Continuity is
built into the infrastructure and the name.

---

## 4. The business model

### 4.1 The revenue ladder

| Rung | What is sold | Evidence |
|---|---|---|
| Data | Databases sold privately or on forums; leftovers dumped free "because they had already made enough money" | 2020–21 [3] |
| Ransom | "Pay or we leak", with threatened publication on a DLS | 2021 onward [3][13] |
| Access | Extortion of victims already hacked by someone else ("extortion as a service") | 2023–25 [1] |
| Forum | BreachForums membership, escrow, reputation, advertising | 2023–25 [1][3] |
| Brand | The name itself, licensed implicitly to affiliates who want the pressure it carries | 2024–26 [3] |

### 4.2 Unit economics from the court record

* One victim's dataset was sold **13 times at $5,000** — $65,000 from a
  single breach [3].
* Ransoms as large as **$425,000** are recorded in the Raoult case [3].
* El Mainy allegedly demanded **$30M+** across 30+ victims between July 2023
  and June 2025 and was paid **$6.9M+** [1].
* Snowflake extortion: ~**$2.5M** (36 BTC) from at least three victims between
  November 2023 and October 2024, per the Moucka/Binns indictment [3].
* AT&T reportedly paid ~**$370,000** (5.7 BTC) for deletion, brokered by a
  third party [3].
* Qantas reportedly paid ~**4 BTC (~$400,000)** [3].

### 4.3 Claim inflation is a feature

The gap between the claim and the confirmed number is one of the most
teachable artefacts in this case:

| Victim | Group's claim | Victim's confirmed figure | Source |
|---|---|---|---|
| Pizza Hut Australia (2023) | 30M+ order records, 1M+ customers | ~193,000 customers | [3] |
| Ticketmaster (2024) | 560M records, 1.3 TB, $500k asking price | Live Nation confirmed "unauthorised activity"; no record count | [3] |
| Salesforce campaign (2025) | ~1 billion records across 39–40 brands | Not confirmed as a total; individual victims confirmed subsets | [3][4] |
| Canvas/Instructure (2026) | 275M records, 3.65 TB, 8,809 institutions | Company referred to ~275M users when describing the returned data | [9][10] |

Why it works: the claim is itself a pressure tactic, and journalists,
insurers and boards repeat it before verification. The FBI's 2026 PSA
explicitly warns that the group exaggerates access and sometimes claims
compromising material that does not exist [8].

---

## 5. Tradecraft, year by year

| Year | Access method | Why it worked | Source |
|---|---|---|---|
| 2020–21 | Phishing pages + credential reuse; exposed GitHub tokens; open S3 buckets | Developers leak secrets into repos; buckets were public by default | [3][12][13] |
| 2022–23 | Forum operation; resale and recycling of old data | Distribution channel mattered more than new intrusions | [3] |
| 2024 | Credentials from infostealer logs against Snowflake tenants **without MFA**; "RapeFlake" recon tooling | Customer-side misconfiguration; platform itself not breached | [3] |
| 2025 (H1) | **Vishing**: impersonate IT support, walk the employee through authorising a fake "Data Loader" connected app, then bulk-export via API | Consent screens are trusted; the employee is the control | [4] |
| 2025 (H2) | **SaaS supply chain**: Salesloft Drift OAuth tokens (700+ orgs), then Gainsight tokens (200+) | Third-party integrations carry broad tenant access and are rarely reviewed | [3] |
| 2026 | **Zero-day**: CVE-2026-35273 in Oracle PeopleSoft Environment Management (CVSS 9.8), exploited as a zero-day from 27 May | Internet-facing middleware with weak patch cadence | [6] |
| 2026 (Sept) | **WAF bypass**: `/%50SEMHUB/` — URL-encode one character so string-matching WAF rules miss it while PeopleSoft decodes and routes | Blocking a path string is not patching | [7][14] |

Two technical details worth dwelling on in class:

* **The consent screen is the vulnerability.** In the 2025 campaign no
  software flaw was exploited: the victim clicked "allow" on a connected app
  during a phone call, and the app then had the tenant's data through the
  normal API [4].
* **Encoding beats signatures.** In September 2026 the group reached the same
  vulnerable servlet by requesting `/%50SEMHUB/` instead of `/PSEMHUB/`,
  because many WAF rules match the literal path before decoding, while the
  application server decodes and routes it [7]. Any control that assumes the
  attacker sends canonical paths is decorative.

---

## 6. Notable high-impact activity

| Date | Victim | What was claimed | Confirmed / status | Source |
|---|---|---|---|---|
| May 2020 | Tokopedia, Unacademy, HomeChef, Zoosk, Wishbone, 11+ others | 200M+ records in two weeks, $500–$2,500 per dataset | Companies confirmed subsets | [3] |
| Jul 2020 | Wattpad | 270M records | Confirmed | [3] |
| Jul 2020 | 18 companies | 386M records dumped free | Confirmed dumps | [3] |
| Aug 2021 | AT&T (disputed) | 70M customer records, $200k asking price | AT&T denied sourcing; dataset resurfaced in 2024 | [3] |
| Sep 2023 | Pizza Hut Australia | 30M+ orders, $300k demand | ~193k customers | [3] |
| Apr–Jun 2024 | 165 Snowflake tenants incl. AT&T, Ticketmaster, Santander, Advance Auto Parts, Neiman Marcus, LAUSD | Hundreds of millions of records | Largely confirmed; AT&T confirmed 110M in July 2024 | [3] |
| Jun 2025 | Google, Qantas, Allianz Life, Cisco, Adidas, Chanel, TransUnion, 30+ more | Salesforce data via vishing | Google and others confirmed; Qantas 5.7–6M; Allianz majority of 1.4M | [3][4] |
| Aug 2025 | 700+ organisations via Salesloft Drift | OAuth token abuse | Confirmed by Google and Salesforce | [3] |
| Oct 2025 | 39–40 brands on a dedicated DLS | ~1B records, payment demanded from Salesforce and each victim | Salesforce refused publicly; total unconfirmed | [3] |
| May 2026 | Canvas/Instructure, 8,809 institutions | 275M records, 3.65 TB, "billions" of messages | Company negotiated; data returned with "shred logs" | [9][10] |
| Jun 2026 | 100+ Oracle PeopleSoft customers, 68% higher education | Zero-day CVE-2026-35273 | Mandiant notified 100+ orgs; DLS listing 9 June | [6] |
| Sep 2026 | Dozens of PeopleSoft systems worldwide | Web shells via WAF bypass | Mandiant confirmed renewed exploitation | [7][14] |
| Sep 2026 | FBI jobs/recruitment site (claimed) | "Almost ALL FBI agents and applicants" | Unverified; FBI acknowledged an outage without confirming a breach | [11] |

**Attribution caution for the Snowflake row:** the intrusions are tracked as
UNC5537 and the men charged (Connor Moucka, John Binns) are not the historic
ShinyHunters core; the brand acted as broker and extortionist [3]. Moucka
pleaded guilty in August 2026 [2].

---

## 7. The legal track

| Individual | Alleged role | Action | Status (Dec 2026) | Source |
|---|---|---|---|---|
| Sébastien Raoult ("Sezyo Kaizen") | Member; phishing pages, data sales | Indicted Jun 2021; arrested Morocco May 2022; extradited Jan 2023 | Sentenced Jan 2024: 3 years + >$5M restitution | [12][13] |
| Gabriel Kimiaie-Asadi Bildstein ("Kuroi", "Gnostic Players") | Named co-defendant | Indicted Jun 2021 | Not prosecuted in the US | [2][12] |
| Abdel-Hakim El Ahmadi ("Zac", "Jordan Keso") | Named co-defendant | Indicted Jun 2021 | Not prosecuted in the US | [2][12] |
| Adel Zohair El Mainy ("Yuro", "YuroSH"), 23, Bolbec | Alleged co-founder; later the brand's individual operator | Arrested Jun 2025 (France); indicted Dec 2025 (WDWA); unsealed 21 Dec 2026 | In French custody; charges include wire fraud, aggravated identity theft, conspiracy to run BreachForums | [1] |
| Rafael/Raphael Lenoir ("Hollow", "Clown Piece", "Trihash"), 27–28, Valdalliere | Alleged co-founder; BreachForums | Arrested Sep 2025 (France) | In French custody; same indictment | [1][2] |
| Pepijn van der Stap ("Umbreon"), 24 | Alleged leader of ShinyHunters Mar 2025 – Sep 2026 | Arrested Netherlands mid-Sep 2026; charged with extortion and murder-for-hire | Detained pending trial; denied the plot, called himself a "digital handyman" | [2] |
| Connor Riley Moucka ("Judische") | Snowflake intrusions (UNC5537) | Arrested Canada Oct 2024; indicted Nov 2024 | Pleaded guilty Aug 2026 | [3][2] |
| John Erin Binns ("IRDev") | Snowflake intrusions | Arrested Turkey May 2024 | US proceedings | [3] |
| Kai West ("IntelBroker") | BreachForums admin Aug 2024 – Jan 2025 | Arrested France Feb 2025; SDNY charges Jun 2025 | US proceedings; ~$25M alleged damages | [3] |
| Matthew D. Lane, 19 | PowerSchool extortion (adjacent, not core) | Pleaded guilty Jun 2025 | Sentenced Oct 2025: 4 years | [3] |

### 7.1 What the 2026 indictment actually alleges

The unsealed document (returned December 2025) charges El Mainy and Lenoir
with two conspiracy counts and conspiracy to commit wire fraud; El Mainy
additionally faces two counts of aggravated identity theft and five counts of
wire fraud [1]. Penalties cited by DOJ: up to 10 years for the conspiracy
counts, 27 for conspiracy to commit wire fraud, 20 for each wire fraud count,
and a **mandatory two-year consecutive term** for aggravated identity theft [1].

The narrative parts are the teaching material:

* Between 2020 and 2021 the pair allegedly breached 60+ companies and sold
  the data on RaidForums, EmpireMarket and Exploit [1][13].
* From 2023 El Mainy allegedly **became** the ShinyHunters moniker, extorting
  30+ victims, sometimes for data stolen by others, sometimes keeping data he
  had promised to destroy, and lying to co-conspirators about how much ransom
  he had collected so he could keep more [1].
* The two allegedly founded **BreachForums** in June 2023 and ran it until
  June 2025; El Mainy sold 70 million telco customer records including SSNs
  there in January 2024 [1].
* He planned for arrest by sharing account access so the operation could
  continue and investigators might doubt his identity [1].

### 7.2 The Dutch case

At a hearing on 21 December 2026, Dutch prosecutors alleged that van der Stap
led ShinyHunters from March 2025 to September 2026 and, between 10 and 13
September 2026, solicited the murder of El Mainy and of Google security
researcher **Austin Larsen**, supplying photographs and promising payment [2].
Prosecutors cited a financial link to the group's infrastructure, including a
ChatGPT account used to draft extortion messages. Van der Stap denied intent,
described himself as a "digital handyman" maintaining servers for crypto
payment, and admitted to holding more than €15M in digital currency [2].

Background that matters for the ethics discussion: he had been convicted in
2023 for data theft and extortion (€1.5–2.7M), sentenced to four years (one
suspended), and at the time of the 2026 arrest was leading an offensive
security team at a Dutch cybersecurity firm, having previously worked at
Hadrian and volunteered at DIVD [2].

### 7.3 The violence track

* In August 2025 the group's Telegram account offered **1 BTC per death** for
  Larsen, Charles Carmakal (Google) and researcher Allison Nixon [2].
* The FBI's May 2026 PSA warns that the group threatens victims' families and
  uses **swatting** [8].
* Nixon's account: the threats began in 2024 after the group used AT&T call
  metadata to identify an FBI agent she was working with — retaliation for
  investigating them, not for press interviews [2].

This is the part of the case that changes organisational behaviour: victim
comms plans, law-enforcement liaison and researcher safety become part of the
response, not an afterthought.

---

## 8. Defensive lessons

| Control | Why it matters here | Evidence |
|---|---|---|
| **MFA everywhere, phishing-resistant where possible** | The largest 2024 campaign worked against tenants without MFA; 2025 vishing defeated push/SMS by talking a human through consent, which FIDO2 does not stop by itself but device-bound auth plus conditional access narrows | [3][4] |
| **OAuth/consent governance** | Every employee can grant a third-party app tenant-wide access; review connected apps, restrict user consent, monitor new grants | [4][3] |
| **Third-party integration inventory** | Drift and Gainsight tokens gave access to hundreds of tenants; you cannot protect an integration you have not inventoried | [3] |
| **Patch internet-facing middleware; do not trust path blocks** | PeopleSoft zero-day plus `/%50SEMHUB/` bypass showed that WAF string rules are not a patch | [6][7] |
| **Detection on bulk export, not just on login** | The theft is an API export under a legitimate session; alert on volume, off-hours, new connected app, and unusual user-agent | [4][5] |
| **Assume harassment** | Plan for executive/family threats, swatting and doxxing; brief the comms team with legal and law enforcement | [2][8] |
| **Rotate secrets, not just credentials** | Machine keys, OAuth tokens and API keys survive password resets | [3] |
| **Verify claims before repeating them** | Inflated numbers are a pressure tactic and a reputational trap for victims | [3][8] |

---

## 9. The lab

No exploit here: the artefacts are a **tabletop**, a **detection pack** and a
**claim-verification exercise**.

* [`lab/TABLETOP.md`](lab/TABLETOP.md) — a three-hour incident-response
  tabletop built from the 2025 vishing campaign and the 2026 PeopleSoft wave,
  with timed injects, role cards, decision points and a marking rubric.
* [`lab/detection/`](lab/detection/) — Salesforce Event Monitoring and
  SetupAuditTrail queries, Entra ID and Okta hunting, PeopleSoft access-log
  and filesystem checks, Suricata rules for `/PSEMHUB/` including the encoded
  variant, and a Sigma rule for MeshCentral agent installation.
* [`lab/data/`](lab/data/) — `claims_vs_confirmed.csv` plus
  [`verify_claims.py`](lab/data/verify_claims.py), a tested script that
  computes claim-to-confirmation ratios and flags unverifiable claims, for the
  "do not repeat the number" exercise.

**Safety note:** nothing here is a tool against a live system. The detection
content is read-only hunting logic; the tabletop is paper.

---

## 10. Exercises

1. **Map the franchise.** Draw the 2026 structure (clusters, brand, DLS,
   forum, affiliates) and mark every edge with the evidence that supports it.
   Which edges are inference rather than fact? (20%)
2. **Reconstruct the vishing chain.** From the GTIG report [4], write the
   attack as a sequence diagram, then list the three control points where a
   defensible stop existed and why each is hard to operate at scale. (20%)
3. **Claim audit.** Run `verify_claims.py` on the supplied dataset, then add
   two victims of your own from the archived sources and state your confidence
   in each number. (15%)
4. **Detection.** Write one alert that would fire on the 2025 Salesforce
   export but not on normal analyst activity, and one that would catch
   `/%50SEMHUB/`. Test both against the sample log lines supplied. (20%)
5. **Tabletop.** Participate, then write a 400-word after-action note: what
   decision would you make differently and what evidence would change your
   mind? (15%)
6. **Ethics and law.** The Dutch suspect allegedly targeted a researcher. What
   obligations does that create for a university running this module, and for
   students who publish analyses of the group? (10%)

---

## 11. Discussion prompts

* If the brand survives every arrest, is prosecuting individuals a strategy or
  a ritual? What would disruption look like instead?
* Victims pay — AT&T, Qantas, Instructure reportedly did. Does payment reduce
  harm, fund the next campaign, or both? Use the numbers in §4.
* The 2025 campaign exploited no software vulnerability. Why do we still call
  it a "cyberattack" rather than fraud, and does the label change who is
  responsible?
* The group doxxed its own founders. What does that tell you about trust and
  OPSEC inside a franchise, and how should investigators use it?

---

## 12. References

Numbered citations in the text map to these. Full snapshots, hashes and
retrieval dates are in [`sources/index.csv`](sources/index.csv); the annotated
version with "why read it" notes is in [`references.md`](references.md).

1. U.S. Department of Justice, Office of Public Affairs, *Two Members of
   'ShinyHunters' Hacking Group and Founders of 'BreachForums' Indicted*,
   21 Dec 2026. `sources/01-doj-2026-indictment.md`
2. Krebs on Security, *Alleged ShinyHunters Members Indicted as Murder-for-Hire
   Details Emerge*, 21 Dec 2026. `sources/02-krebs-2026-indictment.md`
3. Sekoia TDR with Beazley Security, *Gotta breach 'em all! The journey of
   ShinyHunters*, 1 Oct 2026. `sources/03-sekoia-2026-history.md`
4. Google Threat Intelligence Group, *The Cost of a Call: From Voice Phishing
   to Data Extortion*, 4 Jun 2025 (updated Aug 2025).
   `sources/04-gtig-2025-cost-of-a-call.md`
5. FBI/IC3, *Cyber Criminal Groups UNC6040 and UNC6395 Compromising Salesforce
   Instances for Data Theft and Extortion*, FLASH CSA-2025-250912, 12 Sep 2025.
   `sources/05-fbi-flash-2025-250912.md`
6. Mandiant/GTIG, *ShinyHunters Targets Education Sector with Oracle PeopleSoft
   Exploit*, 11 Jun 2026. `sources/06-gtig-2026-peoplesoft-education.md`
7. Mandiant/GTIG, *ShinyHunters Renewed Mass Exploitation Campaign Targeting
   Oracle PeopleSoft*, 25 Sep 2026.
   `sources/07-gtig-2026-peoplesoft-renewed.md`
8. FBI/IC3, *ShinyHunters: Cyber Criminal Group Attacks Learning Management
   System*, PSA I-051526-PSA, 15 May 2026. `sources/08-fbi-psa-2026-canvas.md`
9. Inside Higher Ed, *Instructure Pays Ransom to Canvas Hackers*, 11 May 2026.
   `sources/09-insidehighered-2026-canvas.md`
10. CyberScoop, *Instructure claims hackers returned stolen Canvas data after
    an extortion standoff*, 11 May 2026. `sources/10-cyberscoop-2026-canvas.md`
11. Nextgov/FCW, *ShinyHunters claims FBI data theft, demands bureau retract
    cyber warning*, 22 Sep 2026. `sources/11-nextgov-2026-fbi-claim.md`
12. U.S. Attorney's Office, W.D. Washington, *Alleged French cybercriminal to
    appear in Seattle on indictment* (Raoult extradition), 26 Jan 2023.
    `sources/12-doj-2023-raoult-extradition.md`
13. U.S. Attorney's Office, W.D. Washington, *Member of notorious
    international hacking crew sentenced to prison* (Raoult), 9 Jan 2024.
    `sources/13-doj-2024-raoult-sentencing.md`
14. The Record (Recorded Future News), *ShinyHunters exploiting workarounds for
    Oracle PeopleSoft bug, Mandiant warns*, 28 Sep 2026.
    `sources/14-record-2026-peoplesoft.md`

---

## 13. Method note and caveats

* **Source hierarchy.** Government filings and agency alerts first (1, 5, 8,
  12, 13); named vendor research with published methodology second (3, 4, 6,
  7); reporting third (2, 9, 10, 11, 14). Where reporting and primary sources
  disagree — Lenoir's age (27 in the indictment, 28 in Krebs) — the case study
  flags the discrepancy rather than picking one.
* **Allegations are allegations.** The 2026 indictment is a charging document;
  all defendants are presumed innocent. This is stated in the DOJ release
  itself [1] and is repeated here deliberately.
* **Group claims are marketing.** Record counts in the leak-site columns are
  the group's own numbers unless a victim confirmed them. The FBI says the
  group exaggerates and sometimes invents material to pressure victims [8].
* **Attribution is layered.** "ShinyHunters" refers, at different times, to a
  French crew, a BreachForums administrator handle, an extortion brand, and a
  cluster inside SLSH. Google's UNC identifiers are the cleanest way to keep
  those apart [3][4].
* **Archive limits.** The Sekoia snapshot is truncated in the 2026 section;
  BleepingComputer and Reuters blocked automated capture. See
  [`sources/NOTICE.md`](sources/NOTICE.md).
* **Researcher safety.** This case study names researchers who were targeted
  with violence. Quote only what is already published; do not add personal
  details, and do not reproduce imagery of the suspects beyond what the
  primary reporting published.

---

*Educational use only. Nothing in this case study authorises contact with, or
investigation of, any person or system. The individuals named are subjects of
public court proceedings and public reporting; allegations are not findings of
guilt.*
