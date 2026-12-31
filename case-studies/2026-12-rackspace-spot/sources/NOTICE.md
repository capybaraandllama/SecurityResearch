# Source archive — provenance and limits

This directory holds the citation set for `case-studies/2026-12-rackspace-spot/`. Everything in
`SUMMARY.md`, `references.md` and `timeline.csv` that carries a date, a number or a quotation points
at one of the files listed in `index.csv`.

## The shape of this particular record

For most incidents the archive holds the company's own announcements. Here it cannot: Rackspace
published no advisory, posted the wind-down on a status page that no longer resolves (file 08), and
filed nothing with the SEC that mentions the incident (file 09). The **customer notification** was
never public — it exists in this archive only as quotations inside reporting. So the citation set is
reporting, plus one launch press release, plus two dated records of absence.

That is stated up front because it changes how the study must be read: where a sentence quotes
Rackspace, the quote came through a reporter, and `references.md` names which reporter for each one.

## How the files were captured

- Retrieved on **2026-12-31** from the URLs in `index.csv`, over the public web.
- Each `.md` is the page's readable text: HTML tags, site navigation, scripts and advertising
  stripped. Where an article embedded a photograph or a newsletter banner, only its caption text
  survives.
- `sha256` in `index.csv` is the hash of the archived file as it sits in this directory.
- `rackspace-spot-sources-2026-12-31.zip` holds every `.md` here plus this notice and the index.

## Known limits

- **No primary document.** See above. Files 01 and 02 are reporting built on notifications the
  outlet obtained; file 03 quotes a notification its reporter saw. None of the three publishes the
  notification in full, and the notification itself is not archived here because it was never
  public.
- **Files 08 and 09 are records of absence, not sources.** 08 records that both Spot hostnames fail
  to resolve; 09 records that EDGAR holds no filing about the incident in the window checked.
  Neither supports a factual claim about the incident itself.
- **File 06 is tertiary.** It is a brief that says plainly it relays BleepingComputer. It is cited
  only where `SUMMARY.md` says the fact is stated more plainly there than elsewhere.
- **Community sources are not used.** The Reddit discussion in which Platform9's co-founder
  explained the console outage, and a customer thread on LowEndTalk, are referred to in
  `references.md` and cited nowhere in the study.
- **Low-quality pages were excluded on purpose.** Several sites republish [1] under their own
  bylines with invented detail; none is cited.

*Educational use only.*
