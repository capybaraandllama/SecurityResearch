# 11 — GreyNoise: exploitation consolidates (2 Feb 2026)

- URL: https://www.greynoise.io/blog/react2shell-exploitation-consolidates
- Publisher: GreyNoise Research
- Published: 2 February 2026
- Retrieved: 2026-12-28
- Role: the late-stage picture — what the campaign turned into two months on.

## Passages used

> Two months after CVE-2025-55182 was disclosed on December 3, 2025, exploitation activity targeting React Server Components has consolidated significantly. GreyNoise telemetry from the past seven days shows that two IP addresses now account for 56% of all observed exploitation attempts, down from 1,083 unique sources.

> CVE-2025-55182 is a CVSS 10.0 pre-authentication remote code execution vulnerability with a public Metasploit module. Exploitation requires only a single HTTP POST request.

Table as published: `193.142.147[.]209` — 488,342 sessions (34%) — reverse shell to port 12323; `87.121.84[.]24` — 311,484 sessions (22%) — XMRig cryptominer. 1,419,718 attempts in the seven-day window, 1,083 unique source IPs overall.

Staging infrastructure for the miner: `205.185.127[.]97` and `176.65.132[.]224`, both serving identical payloads.

## Why it matters for the case study

This is the "after" half of the story: an opportunistic wave that settles into two monetisation pipelines — cryptomining and interactive shells. It also supplies the Metasploit-module fact, which changes the threat model from "skilled attacker with a payload" to "anyone with a scanner", and it is the source for the last row of the timeline.
