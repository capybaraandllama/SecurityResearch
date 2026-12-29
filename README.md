# SecurityResearch

Case studies for a 4th-year security module: one real incident per folder,
with the technical analysis, a reproducible lab, detection content and the
questions I want students to argue about.

The rule for everything in here: **claims are sourced, and anything that can
be executed has been executed.** If a step has not been run, it says so.

---

## Contents

| Case study | Topic | Lab |
|---|---|---|
| [`case-studies/2026-12-nemesiis/`](case-studies/2026-12-nemesiis/) | NemesIIS (CVE-2026-142748): pre-auth RCE in ASP.NET on .NET Framework via IIS, mass-exploited 9 Dec 2026 | Windows Server 2022 VM + check-only PoC + IIS honeypot + log triage |
| [`case-studies/2026-12-shinyhunters/`](case-studies/2026-12-shinyhunters/) | ShinyHunters: a data-theft and extortion brand that outlived its founders — formation, business model, 2020–26 campaigns, US/French/Dutch prosecutions | Tabletop (vishing → extortion) + detection pack (Salesforce, Entra/Okta, PeopleSoft) + claim-verification tool; 14 archived sources |
| [`case-studies/2026-12-php2shell/`](case-studies/2026-12-php2shell/) | PHP2Shell (CVE-2026-109618, CVE-2026-109619): pre-auth RCE in PHP's request startup, exploited before disclosure, 21 Oct 2026 | Apache mod_php A/B range (PHP 8.4.26 vs 8.4.27) + startup-OOM trigger + decoy + log triage, Sigma and Suricata; 23 archived sources |
| [`case-studies/2026-12-react2shell/`](case-studies/2026-12-react2shell/) | React2Shell (CVE-2025-55182): unauthenticated RCE in the React Server Components "Flight" decoder — prototype pollution to the `Function()` constructor — exploited within 48 hours of the 3 Dec 2025 disclosure | Node/Next.js A/B range (15.5.6 vs 15.5.10) + check-only probe + access-log triage + Sigma and Suricata; 12 archived sources |
| [`case-studies/2026-12-target/`](case-studies/2026-12-target/) | Target 2013: a phished vendor credential, a flat cardholder network, and twelve days of unanswered anti-intrusion alerts — a case about response, not detection | Two-sided wargame (Red / Blue / White, five rounds, paper only) with organiser guide, answer key and adjudication tables; 10 archived sources |

## Layout

```
case-studies/<date>-<slug>/
├── README.md            the case study (background, timeline, analysis, detection, exercises)
├── references.md        annotated sources
└── lab/
    ├── LAB-GUIDE.md     build the vulnerable range, exploit it, verify the fix
    ├── poc/             minimal, lab-scoped proof of concept
    ├── honeypot/        sensor that logs scanners and fakes the vulnerable reply
    ├── detection/       triage script, Sigma, Suricata, hunting queries, sample logs
    └── vm/              unattended Windows build (autounattend + PowerShell)
```

Not every case has an exploit. Where the incident was an abuse of legitimate
access, the lab is a **paper wargame** with an organiser guide, a participant
pack and an adjudication table — see `case-studies/2026-12-target/lab/wargame/`.
A game still counts as hands-on: the participants make the decisions and get
marked on them.

## How to use a case study

* **Read** the case study first (§2–§6). The lab assumes the vocabulary.
* **Build** the range; snapshot the clean state; only then exploit it.
* **Break** the range: apply the mitigation, the patch, the reboot, and see
  which one actually removes the vulnerability.
* **Detect** it: the same traffic through the triage script, Sigma and
  Suricata rules, with the false positives you will hit in a real estate.

Each lab ends with a worksheet and a marking split. Exercises are designed to
be answerable from the artefacts the student produced, not from memory.

## Adding a case study

Copy [`STUDY-TEMPLATE.md`](STUDY-TEMPLATE.md) to
`case-studies/<YYYY-MM>-<slug>/README.md` and fill it in. Keep the shape:
what happened → why it matters → how it works → timeline → detection →
mitigation → lab → exercises. If you cannot source a number, do not state it.

## Ethics and scope

All material is for isolated labs and for defending systems you are
responsible for. Every lab is built to run offline or on a host-only network.
Running any of this against systems you do not own, or do not have written
permission to test, is a criminal offence in most jurisdictions (US CFAA, UK
Computer Misuse Act, and equivalents elsewhere). The public exploit code
referenced in the case studies is included for instructor reference only;
the course PoCs are deliberately check-only.

## Licence

Code: MIT. Prose and diagrams: CC BY-SA 4.0. Third-party quotes remain with
their authors and are attributed in each case study.
