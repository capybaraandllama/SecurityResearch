# Source archive — provenance and limits

This directory holds the citation set for `case-studies/2026-12-rackspace-exchange/`.
Everything in `SUMMARY.md`, `references.md` and `timeline.csv` that carries a date,
a number or a quotation points at one of the files listed in `index.csv`.

## How these files were captured

- Retrieved on **2026-12-31** from the URLs in `index.csv`, over the public web.
- Each `.md` is the page's readable text: HTML tags, site navigation and scripts were
  stripped. Two kinds of source needed more than the article extractor:
  - **SEC filings** (04, 05, 06) were fetched directly from EDGAR and stripped of markup,
    because the extractor dropped the table text of the 8-Ks. Tables in the 10-K are
    flattened, so a financial table's columns may run together — cite the sentences,
    not the columns.
  - **The status page** (01) was fetched from the page's own HTML and split into its 34
    entries, each keeping its posted clock and date. The article extractor cut the
    thread off part-way through 12/02, which is exactly the part a study needs.
- The **court complaint** (15) is `pdftotext -layout` output of the 37-page PDF.
- `sha256` in `index.csv` is the hash of the archived file as it sits in this directory,
  so a reader can confirm the copy has not been edited.
- `rackspace-exchange-sources-2026-12-31.zip` holds every `.md` here plus this notice
  and the index, for offline reading.

## Known limits

- **The status page is a live application.** Entries can be edited after posting, and
  the wording archived here is the wording on 2026-12-31. Where a claim changed over
  time — the root cause especially — `timeline.csv` records both versions with their
  dates rather than collapsing them.
- **Two Rackspace pages are not archived because they are no longer served.** Both
  returned HTTP 404 on the retrieval date: the incident landing page and the data
  recovery resources page. Files 03 and 16 record the checks. This is the reason the
  archive exists.
- **The Play leak-site claim is not archived.** No public claim by Play about Rackspace
  is established in the sources held here, so none is asserted anywhere in the study.
  The attribution comes from Rackspace's own status update and from reporting, not from
  the actor's site.
- **CISA AA23-352A is a revised document.** It was published 2023-12-18 and last
  revised 2025-06-04; the snapshot is the 2025 revision, and its "approximately 900
  affected entities" figure is dated "as of May 2025" on the page.
- **The lawsuit is a pleading, not a finding.** File 15 is the plaintiffs' complaint.
  It is cited only for what was filed and when, and every reference to its content is
  marked as an allegation.

## Nothing here is a live target

No credentials, no customer data and no exploit code are archived. The technical
sources describe a patched vulnerability; the lab, when it is written, will run against
a range under the author's control.

*Educational use only.*
