# Source archive — provenance and limits

This directory holds the citation set for `case-studies/2026-12-php2shell/`.
Everything in `README.md`, `references.md` and `timeline.csv` that carries a
number points at one of the files listed in `index.csv`.

## How these files were captured

- Retrieved on 2026-12-23 from the URLs in `index.csv`, over the public web.
- Each file is the page's readable text: HTML tags, site navigation, scripts
  and most images were removed. Where a page is an application rather than an
  article (cve.org, GitHub advisories) the extraction depends on what the
  server rendered for an anonymous request; those limits are noted per file.
- The `Snapshot note` field in `index.csv` states, for every file, whether it
  is a full text capture, a partial one, or an excerpt. Read it before
  quoting a source.
- `sha256` is the hash of the archived file as it sits in this directory, so a
  reader can confirm the copy has not been edited.

## Known limits

- Screenshots, diagrams and videos on the vendor pages are not archived; the
  prose that describes them is.
- The two cve.org records are partial: affected-version tables and reference
  lists are rendered client-side and did not survive extraction.
- The GitHub honeypot report is partial: the blob view elides long tables.
- `23-php-changelog-excerpts.md` is an excerpt by design (the security-relevant
  head of three release sections), not the whole changelog.
- Nothing here is a substitute for the live page. Where a vendor later revises
  a post (Datadog, Zscaler, Tenable and CISA all did), the revision date is in
  the header and the text captured is the revision in force on 2026-12-23.

## Copyright

The documents are the property of their publishers: the PHP Group and The PHP
Foundation, GitHub advisories authored by the PHP security team, Calif
Research, Wiz, Datadog, Zscaler, Tenable, CISA, CERT-EU, NCSC-NL, AWS, OpenAI,
and the individual researchers named in each header. They are archived here
under the ordinary educational-use exception for a university course
deliverable, unmodified apart from the removal of page chrome and the
addition of a provenance header. Do not redistribute this directory as a
standalone collection; link the originals instead.

Material marked TLP:CLEAR at source (the NCSC-NL repository) keeps that
marking when quoted.
