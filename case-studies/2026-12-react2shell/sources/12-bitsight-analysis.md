# 12 — Bitsight: initial analysis of React2Shell exploitations (18 Dec 2025)

- URL: https://www.bitsight.com/blog/cve-2025-55182-analysis-of-react2shell-exploitations
- Publisher: Bitsight (João Godinho)
- Published: 18 December 2025
- Retrieved: 2026-12-28
- Role: honeypot volumes, payload and port distribution, botnet adoption.

## Passages used

> On December 4th we started observing fingerprinting attempts for these vulnerabilities and on December 5th we started observing exploitation attempts.

> It took less than 48h for threat actors to start exploiting this RCE vulnerability … we estimate over 50% of exposed instances to be vulnerable.

> From the time React2Shell was disclosed up until December 9th our honeypots had over 68k requests that were directly related to the React2Shell vulnerability. Of these 68k requests, 66k (97%) were attempting to exploit the RCE and of those, less than 5k (7%) contain actual malicious code (i.e. were exfiltrating information and/or fetching other payloads).

> Of all the nearly 5k payloads, there were only 42 unique different exploits being used … We observed these payloads being run against 60 different ports, with the top 5 being: 3000, 3001, 3002, 80 and 8080.

Named adopters, as listed: InfectedSlurs, Rondo and Outlaw botnets; three mining botnets; three Mirai payloads.

## Why it matters for the case study

The 68k / 97% / 7% / 42-payload / 60-port numbers are the case study's calibration figures: most traffic is noise, a small fraction is real, and the same handful of exploits is recycled. The port distribution (3000 first) tells a student what a Next.js estate looks like from outside, and the ~48-hour figure is quoted in §2 and §5.
