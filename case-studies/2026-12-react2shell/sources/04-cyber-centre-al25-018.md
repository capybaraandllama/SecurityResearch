# 04 — Canadian Centre for Cyber Security, alert AL25-018

- URL: https://www.cyber.gc.ca/en/alerts-advisories/al25-018-vulnerability-affecting-react-server-components-cve-2025-55182
- Publisher: Canadian Centre for Cyber Security (Cyber Centre)
- Published: 4 December 2025
- Retrieved: 2026-12-28
- Role: national CERT view, including the duplicate-CVE fact and the interim mitigations.

## Passages used

> On December 3, 2025, the Cyber Centre became aware of a critical pre-authentication remote code execution (RCE) vulnerability, tracked as CVE-2025-55182, in the React Server Components (RSC) "Flight" protocol affecting React 19 ecosystems and frameworks that implement it, most notably Next.js.

> The Cyber Centre has observed open-source reporting indicating that multiple Proofs of Concept (PoC) are available and that the vulnerability can easily be exploited in the wild.

Affected downstream list given in the alert: Next.js (15.x, 16.x and 14.3.0-canary.77+), with the note that **CVE-2025-66478 has been declared a duplicate of CVE-2025-55182**; Vite RSC plugin; Parcel RSC plugin; React Router RSC preview; RedwoodSDK; Waku.

Interim mitigations, verbatim order: enable a WAF to block malformed requests to Server Function endpoints; restrict access by network ACLs or firewalls; temporarily disable RSC.

> On December 3, 2025, and in response to this vulnerability, the Cyber Centre released AV25-804.

## Why it matters for the case study

This is the source for two things the case study leans on: that CVE-2025-66478 is a duplicate rather than a second bug, and that the three interim mitigations (WAF, network ACL, disable RSC) are the standard advice — none of which is a patch. It is also the Canadian-institution framing, useful for a Langara cohort.
