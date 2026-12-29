# 02 — GitHub advisory GHSA-fv66-9v8q-g76r (react/react)

- URL: https://github.com/react/react/security/advisories/GHSA-fv66-9v8q-g76r
- Publisher: React (GitHub Security Advisory), published by zpao
- Published: 3 December 2025
- Retrieved: 2026-12-28
- Role: advisory metadata — severity, vector, CWE, package/version matrix, credit.

## Passages used

> Critical zpao published GHSA-fv66-9v8q-g76r Dec 3, 2025

Package matrix, verbatim: `react-server-dom-parcel`, `react-server-dom-turbopack` and `react-server-dom-webpack`, affected `19.0.0, 19.1.0, 19.1.1, 19.2.0`, patched `19.0.1, 19.1.2, 19.2.1`.

> Severity: Critical 10.0 / 10
> CVSS vector: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H`
> CVE ID: CVE-2025-55182
> Weaknesses: CWE-502 Deserialization of Untrusted Data
> Credits: lachlan2k (Finder)

## Why it matters for the case study

The CVSS vector is the one quoted in §1 and §2: scope-changed (S:C), network, no privileges, no user interaction. The CWE-502 label is what ties this case to the classic deserialization lecture, and the credit confirms the finder independently of the blog post.
