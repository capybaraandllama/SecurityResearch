# Source archive — provenance and limits

This folder is the citation set for the Target 2013 case study and the wargame
built on it. Every bracketed number in `../README.md`, `../lab/wargame/` and
`../references.md` resolves through this list.

## What was captured

10 documents fetched on **2026-12-26** (UTC) from the public web:

| # | Document | Publisher | Type |
|---|---|---|---|
| 01 | Target Cyber Attack: A Columbia University Case Study (SIPA-21-0021.1) | Columbia SIPA Case Consortium | teaching case |
| 02 | Protecting Personal Consumer Information… S. Hrg. 113-531, containing "A 'Kill Chain' Analysis of the 2013 Target Data Breach" | U.S. Senate Commerce Committee / GPO | government |
| 03 | "Sources: Target Investigating Data Breach" (18 Dec 2013) | Krebs on Security | reporting |
| 04 | "Cards Stolen in Target Breach Flood Underground Markets" (20 Dec 2013) | Krebs on Security | reporting |
| 05 | "A First Look at the Target Intrusion, Malware" (15 Jan 2014) | Krebs on Security | reporting |
| 06 | "Target Hackers Broke in Via HVAC Company" (5 Feb 2014) | Krebs on Security | reporting |
| 07 | "Inside a Targeted Point-of-Sale Data Breach" (24 Jan 2014) | Dell SecureWorks CTU | vendor research |
| 08 | "FACT SHEET: Safeguarding Consumers' Financial Security" (17 Oct 2014) | The White House | government |
| 09 | Executive Order — Improving the Security of Consumer Financial Transactions (17 Oct 2014) | The White House | government |
| 10 | "Remarks by the President on Protecting American Consumers" (17 Oct 2014) | The White House | government |

`index.csv` carries the URL, publication date, retrieval date, size and SHA-256
of each snapshot. `target-sources-2026-12-26.zip` is the same set, zipped for
offline reading.

## Known limitations

* **01 is a text mirror of a PDF, not the PDF.** The reader kept the prose and
  the footnote markers, so quotations and figures survive; the annex charts
  (the Arato Labs flow chart, the cost graph) are images and did not. Two facts
  used in this study — the CEO's four-day justification and the resignations of
  the CEO and CIO — are quoted from 01's prose and are footnoted there to CNBC
  and the New York Times respectively. Where the Senate record also carries a
  fact, this study cites 02 as well.
* **07 is a partial capture.** Only the opening of the Dell SecureWorks report
  survived extraction (about 1,200 characters, covering the "POSWDS" malware
  family and the internal staging path). It is used in this study only for the
  detail that the attackers staged card data on an internal server over a file
  share before the external transfer, which is also independently described in
  02. Read the original for the full technical analysis.
* **Two sources could not be archived and are not relied on alone.** The
  Bloomberg Businessweek story ("Missed Alarms and 40 Million Stolen Credit
  Card Numbers", 13 Mar 2014) is behind a paywall, and Target's own press
  releases of 19 Dec 2013 and 10 Jan 2014 sit on `pressroom.target.com`, which
  no longer serves them. Both are quoted by the Senate report [02], so every
  fact that originates there is cited to 02 in this study, not to the original.
* **Snapshots are text, not pixel copies.** Navigation, images and cookie
  banners were stripped; numbers and quotations were not edited.
* The Senate document [02] is the whole hearing record, not only the staff
  report: the report is at pages 2–11, followed by the FTC's, Target's and
  Visa's prepared statements. It is worth reading the Target statement (p. 26)
  against the staff report for how the same events read from inside.

## Copyright

Each document remains the property of its publisher and is included for
scholarship — quotation and verification in a taught case study, with
attribution and a link back to the original. Documents 02, 08, 09 and 10 are
U.S. government works and in the public domain. Do not redistribute this
archive commercially; cite the original URLs instead.

If you are a publisher and want a file removed, delete it from `sources/` and
regenerate the zip; the footnotes still resolve to the public URL.
