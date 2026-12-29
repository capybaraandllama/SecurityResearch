# Source archive — provenance and limits

This directory holds the citation set for `case-studies/2026-12-react2shell/`.
Every number and quotation in `README.md`, `references.md` and `timeline.csv`
points at one of the files in `index.csv`.

## How these files were captured

- Retrieved on 2026-12-28 from the URLs in `index.csv`, over the public web.
- **These are excerpts, not full-text archives.** Each file holds the passages the
  case study relies on, quoted verbatim, plus a line saying why the source
  matters. The surrounding page text, navigation, scripts and images are not
  reproduced. `index.csv` says `EXCERPT` in the snapshot note for every file, and
  the SHA-256 hashes cover the excerpt as stored here, not the live page.
- Where a page is an application rather than an article (cve.org, GitHub), the
  extraction depends on what that page renders server-side; the affected-version
  tables are recorded as text in the note rather than copied markup.

## What is cited but not archived

`README.md` §12 lists three analysis sources that are cited and not stored here:

- defusedcyber, "React2Shell exploitation: a short summary of honeypot activity"
  (7 Dec 2025) — attack path list, Turnt, file hashes.
- Trend Micro, "CVE-2025-55182: React2Shell analysis" — the root-cause loop and
  the four-stage chain description.
- OX Security, "Going granular" (11 Dec 2025) — the prototype-pollution walkthrough.

They are named rather than archived because the case study quotes single
sentences from each; if a claim in this folder ever needs to be defended in more
depth than that, archive them before the next revision.

Public exploit repositories (maple3142's gist, `msanft/CVE-2025-55182`, and the
other GitHub reproductions) are referenced, never copied. The lab's probe is
derived from the published payload structure and is deliberately fixed-command.

## Numbers to re-check before teaching this again

Everything time-sensitive is dated in the README. The ones most likely to move:
GreyNoise's campaign totals (they update the same post), Bitsight's honeypot
counts, and the Next.js patched-version table — React's advisory has been amended
at least twice (11 Dec 2025, 26 Jan 2026), so re-read it before each term.
