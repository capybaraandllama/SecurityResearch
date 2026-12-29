# 06 — react.dev: Denial of Service and Source Code Exposure in RSC

- URL: https://react.dev/blog/2025/12/11/denial-of-service-and-source-code-exposure-in-react-server-components
- Publisher: The React Team
- Published: 11 December 2025; updated 26 January 2026
- Retrieved: 2026-12-28
- Role: the follow-on CVEs, and the Log4Shell comparison the React team itself makes.

## Passages used

> These new vulnerabilities do not allow for Remote Code Execution. The patch for React2Shell remains effective at mitigating the Remote Code Execution exploit.

> **Denial of Service - High Severity**: CVE-2025-55184, CVE-2025-67779, and CVE-2026-23864 (CVSS 7.5) … **Source Code Exposure - Medium Severity**: CVE-2025-55183 (CVSS 5.3)

> Security researchers have discovered that a malicious HTTP request can be crafted and sent to any Server Functions endpoint that, when deserialized by React, can cause an infinite loop that hangs the server process and consumes CPU.

On the pattern:

> It's common for critical CVEs to uncover follow-up vulnerabilities. … For example, after Log4Shell, additional CVEs … were reported as the community probed the original fix.

Timeline in the post: 8 Dec affected providers notified; 10 Dec mitigations in place and patches verified; 11 Dec DoS reported by Shinsaku Nomura, patches published for CVE-2025-55183 and CVE-2025-55184, and CVE-2025-67779 found internally the same day.

## Why it matters for the case study

Exercise 5 asks students to triage non-10.0 CVEs from the advisory text alone, and this is that text: two DoS families and a source-exposure bug, same packages, same versions. The Log4Shell comparison is the React team's own framing of the "probe the patch" pattern, which is worth quoting rather than inventing.
