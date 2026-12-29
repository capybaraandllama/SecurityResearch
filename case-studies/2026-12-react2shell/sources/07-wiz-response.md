# 07 — Wiz: React2Shell (CVE-2025-55182), everything you need to know

- URL: https://wiz.io/blog/critical-vulnerability-in-react-cve-2025-55182
- Publisher: Wiz Research
- Published: December 2025 (updated after public exploits appeared)
- Retrieved: 2026-12-28
- Role: the nickname, the default-configuration claim, and the first exploitation telemetry.

## Passages used

> **CVE-2025-55182** is a critical unauthenticated RCE vulnerability in the React Server Components (RSC) "Flight" protocol.

> **Default configurations are vulnerable** – a standard Next.js app created with `create-next-app` and built for production can be exploited with no code changes by the developer.

> *UPDATE:* Public RCE exploits are now available.

> Wiz is tracking rapidly expanding exploitation of CVE-2025-55182 since the full proof of concept exploit became public. Our sensors have identified multiple victims compromised starting December 5 at 6:00 AM UTC, primarily targeting internet-facing Next.js applications and Kubernetes containers.

> Wiz observed attackers establish shells to harvest credentials from environment variables, filesystems, and cloud instance metadata. In one compromised environment, Wiz identified an actor attempting to identify AWS credentials and Base64 encode them, likely in preparation for exfiltration.

> At a separate cloud environment, exploitation was followed by a shell script that attempted to install the sliver malware framework.

## Why it matters for the case study

Two claims in the case study come from here and nowhere else: that a stock `create-next-app` build is exploitable without the developer writing anything, and that the first observed compromises are timestamped 5 December 06:00 UTC. The Sliver detail and the credential-harvesting narrative support §6's "what was stolen".

The nickname itself is Wiz's: the deep-dive post states the vulnerability was "dubbed React2Shell" and points at react2shell.com.
