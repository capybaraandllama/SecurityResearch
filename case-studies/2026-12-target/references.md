# References — annotated

Ten sources, in the numbering used by [`README.md`](README.md) and
[`lab/wargame/`](lab/wargame/). Archived text for each is in
[`sources/`](sources/) with URLs and SHA-256 in `sources/index.csv`; the zip is
`sources/target-sources-2026-12-26.zip`.

Ordering reflects the hierarchy used throughout this repository: the
government record first where it exists, then contemporaneous reporting, then
the teaching case that frames the assignment. Reliability notes are short and
blunt; a source that can be checked against another has been.

---

**1. Steinberg, Sean; Stepan, Adam; and Neary, Kyle. "Target Cyber Attack: A
Columbia University Case Study" (SIPA-21-0021.1). Columbia University, School of
International and Public Affairs, Case Consortium, for the Picker Center Digital
Education Group, 2021.** `sources/01-sipa-columbia-target-case.txt`

The assigned brief for the module and the reason this study exists. It gives the
narrative spine — vendor → portal → pass-the-hash → POS memory scraper — plus
the executive quotations (Steinhafel's four-day justification), the cost
figures, and the resignations. It is a **teaching case for a policy audience,
not an investigation**: it contains no technical detail on the detection
products, and its central omission is that it never mentions the ignored
alerts, which the Senate record documents in detail. It also compresses the
timeline of the 2014 executive order ("within months of the breach"). Use it for
framing and for quotations, cite the Senate record for anything contested.
Captured as a text mirror of the PDF; the annex charts are images and did not
survive extraction.

**2. U.S. Senate Committee on Commerce, Science, and Transportation.
"Protecting Personal Consumer Information from Cyber Attacks and Data Breaches."
S. Hrg. 113-531, 113th Congress, 2nd session, 26 March 2014 — containing the
Majority Staff report "A 'Kill Chain' Analysis of the 2013 Target Data Breach".**
`sources/02-senate-kill-chain-report.md`

The most useful document in the set, and the backbone of this study. It
establishes the disclosure dates and figures, the PCI certification, the
BlackPOS price range, the exfiltration to a Russian server over plaintext FTP,
and — decisively — that the anti-intrusion product raised urgent alerts on each
exfiltration-malware installation while the security team neither responded nor
permitted automatic deletion, with a second antivirus product flagging the same
server. It is a political document written by committee staff from published
reporting, and it says so; where it speculates it uses "appears to have" and
"suggesting", and those hedges are preserved in this study. The captured file is
the whole hearing, including Target's and Visa's prepared statements, which are
worth comparing against the staff report.

**3. Krebs, Brian. "Sources: Target Investigating Data Breach." Krebs on
Security, 18 December 2013.** `sources/03-krebs-2013-12-18-investigating.md`

The story that broke the breach, one day before Target's confirmation. Short,
sourced to unnamed investigators, and historically important for the sequencing
it establishes: the public learned before the company confirmed. Not a technical
source.

**4. Krebs, Brian. "Cards Stolen in Target Breach Flood Underground Markets."
Krebs on Security, 20 December 2013.** `sources/04-krebs-2013-12-20-cards-flood.md`

Contemporaneous card-shop telemetry: batches of Target cards appearing for sale,
prices, and the success-rate statistics sellers used. This is where students see
that the monetisation started before most of the public relations did — and that
the value of a stolen card decays as banks reissue. Reliability: reporting from
forum observation, unverifiable in detail but consistent with [2].

**5. Krebs, Brian. "A First Look at the Target Intrusion, Malware." Krebs on
Security, 15 January 2014.** `sources/05-krebs-2014-01-15-first-look.md`

The malware analysis. Identifies the POS scraper family as Symantec's "Reedum"
(service name `POSWDS`), reports earlier use from at least June 2013, and
carries the detail this study leans on hardest: a source close to the
investigation said that when the malware was installed, none of the 40-plus
commercial engines used by a multi-scanner flagged it or the related tooling.
Also contains a date worth noticing — Krebs describes Target as becoming aware
on 15 December, three days before his story, which does not match the Senate's
"notified by DOJ on 12 December". Treat as excellent reporting with a date
discrepancy; the study notes both.

**6. Krebs, Brian. "Target Hackers Broke in Via HVAC Company." Krebs on
Security, 5 February 2014.** `sources/06-krebs-2014-02-05-hvac-vendor.md`

The vendor story, plus the drop hosts (Miami, Brazil) and the timeline of POS
installation. Uniquely valuable because it prints, verbatim, the vendor's own
statement: that Fazio Mechanical does not perform remote monitoring or control
of HVAC/refrigeration for Target, that its connection was "exclusively for
electronic billing, contract submission and project management", and that its
security was "in full compliance with industry practices". Every account of this
breach that asserts remote HVAC access is choosing one side of a public dispute;
this study presents both.

**7. Jarvis, Keith and Milletary, Jason. "Inside a Targeted Point-of-Sale Data
Breach." Dell SecureWorks Counter Threat Unit, 24 January 2014.**
`sources/07-dell-secureworks-pos-analysis.txt`

Vendor research on an actual sample, and the only source here that describes the
internal staging path concretely — the memory scraper's output being moved to an
intermediate server over a file share before the external transfer, with an
internal IP and the apparent domain name. **Partial capture:** only the opening
of the report survived extraction (about 1,200 characters). Used for the staging
mechanism, corroborated by [2]; read the original for the full analysis.

**8. The White House. "FACT SHEET: Safeguarding Consumers' Financial
Security." 17 October 2014.** `sources/08-whitehouse-buysecure-factsheet.md`

The BuySecure initiative, one page, in the administration's own words. Names
Target alongside Home Depot, Walgreens and Walmart as retailers rolling out
chip-and-PIN terminals, and states that Target had installed chip-and-PIN
readers in all 1,801 stores. Government source, but a political one: it is a
statement of commitments, not an audit of them.

**9. The White House. "Executive Order — Improving the Security of Consumer
Financial Transactions." 17 October 2014.** `sources/09-whitehouse-eo-payments.md`

The order itself: federal payment terminals and cards to move to chip-and-PIN.
Narrower than press coverage suggested at the time — it binds the federal
government and uses its purchasing power as leverage, and does not mandate
anything for private retailers. Worth reading in full before anyone in a seminar
claims it regulated the retail sector.

**10. The White House. "Remarks by the President on Protecting American
Consumers." 17 October 2014.** `sources/10-obama-remarks-buysecure.md`

The speech, which is where the causal story gets made: the retail breaches are
named, the chip-and-PIN transition is framed as the response, and the retailers
are thanked by name. Useful precisely because it shows how a series of breaches
becomes a policy narrative, with the technical specifics flattened out.

---

## Not archived, and how they are handled

Two sources matter to the record and could not be captured:

* **Bloomberg Businessweek, "Missed Alarms and 40 Million Stolen Credit Card
  Numbers: How Target Blew It" (13 March 2014)** — the origin of the
  ignored-alerts story. Paywalled. Its findings reach this study through the
  Senate report's citation [2], which is where the quotes and the sequence come
  from.
* **Target's own press releases of 19 December 2013 and 10 January 2014** — the
  40M and 70M disclosures. The original URLs no longer serve the documents.
  Both are quoted and dated inside [2].

Where a fact originates in either, this study cites [2], never the unread
original. `sources/NOTICE.md` records the same two gaps for readers who only
have the archive.
