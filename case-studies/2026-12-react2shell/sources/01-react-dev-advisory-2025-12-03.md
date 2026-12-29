# 01 — react.dev: Critical Security Vulnerability in React Server Components

- URL: https://react.dev/blog/2025/12/03/critical-security-vulnerability-in-react-server-components
- Publisher: The React Team (Meta)
- Published: 3 December 2025 (page also carries later updates: follow-on CVEs and a 26 January 2026 DoS)
- Retrieved: 2026-12-28
- Role: primary advisory. Everything in the case study's "at a glance" and timeline that is not attributed elsewhere comes from here.

## Passages used

> On November 29th, Lachlan Davidson reported a security vulnerability in React that allows unauthenticated remote code execution by exploiting a flaw in how React decodes payloads sent to React Server Function endpoints.

> Even if your app does not implement any React Server Function endpoints it may still be vulnerable if your app supports React Server Components.

> The vulnerability is present in versions 19.0, 19.1.0, 19.1.1, and 19.2.0 of: react-server-dom-webpack, react-server-dom-parcel, react-server-dom-turbopack

> A fix was introduced in versions 19.0.1, 19.1.2, and 19.2.1.

> An unauthenticated attacker could craft a malicious HTTP request to any Server Function endpoint that, when deserialized by React, achieves remote code execution on the server. Further details of the vulnerability will be provided after the rollout of the fix is complete.

Affected frameworks listed by the advisory: next, react-router, waku, @parcel/rsc, @vitejs/plugin-rsc, rwsdk.

Next.js upgrade table (as of the 26 January 2026 update): 14.2.35 for 13.3.x–14.x, 15.0.8, 15.1.12, 15.2.9, 15.3.9, 15.4.11, 15.5.10, 16.0.11, 16.1.5, plus canary builds.

Timeline section, verbatim order: 29 Nov reported; 30 Nov Meta confirms; 1 Dec fix created and hosting providers engaged; 3 Dec published to npm and disclosed as CVE-2025-55182.

## Why it matters for the case study

It fixes the discovery date, the CVSS 10.0 rating, the affected and patched version sets, and the "even without server functions" sentence that makes the exposure so wide. It is also the source for the follow-on CVE list (CVE-2025-55183, -55184, -67779, -23864) that the case study's timeline and exercise 5 depend on.
