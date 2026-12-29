# 09 — AWS Security Blog: China-nexus groups rapidly exploit React2Shell

- URL: https://aws.amazon.com/blogs/security/china-nexus-cyber-threat-groups-rapidly-exploit-react2shell-vulnerability-cve-2025-55182/
- Publisher: Amazon Web Services (threat intelligence, MadPot honeypots)
- Published: December 2025 (updated 12 and 29 December)
- Retrieved: 2026-12-28
- Role: attribution, and the indicator list the detection lab quotes.

## Passages used

> Within hours of the public disclosure of CVE-2025-55182 (React2Shell) on December 3, 2025, Amazon threat intelligence teams observed active exploitation attempts by multiple China state-nexus threat groups, including Earth Lamia and Jackpot Panda.

> The vulnerability was responsibly disclosed by Vercel to Meta and major cloud providers, including AWS, enabling coordinated patching and protection deployment prior to the public disclosure of the vulnerability.

> This is in addition to many other unattributed threat groups that share commonality with Chinese-nexus cyber threat activity. The majority of observed autonomous system numbers (ASNs) for unattributed activity are associated with Chinese infrastructure …

On public PoCs:

> Some of the example exploitable applications explicitly register dangerous modules (fs, child_process, vm) in the server manifest, which is something real applications should never do.

Indicators, verbatim:

- Network: HTTP POST with `next-action` or `rsc-action-id` headers; bodies containing `$@`; bodies containing `"status":"resolved_model"`.
- Host: unexpected `whoami`, `id`, `uname`; attempts to read `/etc/passwd`; writes to `/tmp` (for example `pwned.txt`); new processes spawned by node.

Infrastructure table (4 December 2025): `206.237.3.150` Earth Lamia; `45.77.33.136` Jackpot Panda; `143.198.92.82` anonymisation network; `183.6.80.214` unattributed cluster.

## Why it matters for the case study

§6's attribution paragraph and both indicator blocks come from here, and so does exercise 7: AWS is the source that says most public PoCs are broken, with a reason a student can check by reading the repository. The "responsibly disclosed by Vercel to Meta and major cloud providers" line also explains why protections existed before the patches did.
