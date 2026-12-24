# Source archive — provenance and limits

This folder is the citation set for the ShinyHunters case study. Every claim in
`../README.md` that carries a bracketed number points at one of these files
through `../references.md`.

## What was captured

14 documents fetched on **2026-12-23** (UTC) from the public web:

| # | Document | Publisher | Type |
|---|---|---|---|
| 01 | DOJ indictment announcement, 21 Dec 2026 | U.S. DOJ | government |
| 02 | "Alleged ShinyHunters Members Indicted…" | Krebs on Security | reporting |
| 03 | "Gotta breach 'em all! The journey of ShinyHunters" | Sekoia + Beazley | vendor research |
| 04 | "The Cost of a Call: From Voice Phishing to Data Extortion" | Google GTIG | vendor research |
| 05 | FLASH CSA-2025-250912 (UNC6040/UNC6395) | FBI / IC3 | government |
| 06 | "ShinyHunters Targets Education Sector with Oracle PeopleSoft Exploit" | Mandiant / GTIG | vendor research |
| 07 | "ShinyHunters Renewed Mass Exploitation Campaign Targeting Oracle PeopleSoft" | Mandiant / GTIG | vendor research |
| 08 | PSA I-051526-PSA (LMS/Canvas) | FBI / IC3 | government |
| 09 | "Instructure Pays Ransom to Canvas Hackers" | Inside Higher Ed | reporting |
| 10 | "Instructure claims hackers returned stolen Canvas data…" | CyberScoop | reporting |
| 11 | "ShinyHunters claims FBI data theft…" | Nextgov/FCW | reporting |
| 12 | Raoult extradition announcement | DOJ WDWA | government |
| 13 | Raoult sentencing announcement | DOJ WDWA | government |
| 14 | "ShinyHunters exploiting workarounds for Oracle PeopleSoft bug" | The Record | reporting |

`index.csv` carries the URL, publication date, retrieval date, size and
SHA-256 of each snapshot. `shinyhunters-sources-2026-12-23.zip` is the same
set, zipped for offline reading.

## Known limitations

* **03 (Sekoia) is a partial capture.** The page is a ~45-minute read and the
  text extractor capped at 50,000 characters, cutting the middle of the 2026
  section. The parts used in the case study (origins, 2020–2025 narrative,
  attribution caveats) are present. Read the original for the full 2026
  account.
* **BleepingComputer and Reuters blocked automated retrieval** (bot check /
  empty body). Their reporting is cited in the case study only where another
  captured source corroborates it, or is mentioned as "reported by" without
  being used as the sole basis for a fact.
* **Snapshots are text, not pixel copies.** Navigation, images and cookie
  banners were stripped; numbers and quotations were not edited.
* Paywalls and bot walls mean a reader may see a different page today. The
  `retrieved` date is the truth of the snapshot, not of the live site.

## Copyright

Each document remains the property of its publisher and is included here for
scholarship — specifically for quotation and verification in a taught case
study, with attribution and a link back to the original. Government works
(01, 05, 08, 12, 13) are U.S. public domain. Do not redistribute this archive
commercially; cite the original URLs instead.

If you are a publisher and want a file removed, delete it from `sources/` and
regenerate the zip; the case study's footnotes still resolve to the public URL.
