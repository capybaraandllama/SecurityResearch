# References — annotated

Every numbered citation in `README.md` resolves to a snapshot in
`sources/` and to the public URL below. Reliability notes are blunt on purpose:
students should know which claims rest on a charging document, which on a
vendor's telemetry, and which on a single reporter's sourcing.

## Primary — government

**1. U.S. DOJ, Office of Public Affairs, "Two Members of 'ShinyHunters' Hacking
Group and Founders of 'BreachForums' Indicted", 21 December 2026.**
<https://www.justice.gov/opa/pr/two-members-shinyhunters-hacking-group-and-founders-breachforums-indicted>
The charging document summary: names, ages, towns, arrest dates, the 60+
victims in 2020–21, the 30+ extortion victims and $6.9M paid in 2023–25, the
292,000-member BreachForums, the continuity planning, and the statutory
maxima. Note the DOJ's own line: an indictment is an allegation and all
defendants are presumed innocent. Strongest source in the set for actor
economics; weakest for technical detail (none).

**5. FBI/IC3, FLASH CSA-2025-250912, "Cyber Criminal Groups UNC6040 and UNC6395
Compromising Salesforce Instances for Data Theft and Extortion", 12 September
2025.**
<https://www.ic3.gov/CSA/2025/250912.pdf>
Government confirmation that the Salesforce wave was two campaigns (vishing
and Drift token abuse), plus indicators: Mullvad VPN ranges, Tor exits, user
agent strings. Useful because it separates what the FBI will say on the
record from what vendors infer.

**8. FBI/IC3, PSA I-051526-PSA, "ShinyHunters: Cyber Criminal Group Attacks
Learning Management System", 15 May 2026.**
<https://www.ic3.gov/PSA/2026/PSA260515>
Short, victim-facing: harassment, family threats, swatting, and the explicit
warning that the group exaggerates access and sometimes invents compromising
material. This is the best single document for the ethics/comms discussion.

**12. U.S. Attorney's Office, W.D. Washington, "Alleged French cybercriminal to
appear in Seattle on indictment", 26 January 2023.**
<https://www.justice.gov/usao-wdwa/pr/alleged-french-cybercriminal-appear-seattle-indictment-conspiracy-computer-intrusion>
Raoult's extradition and the nine-count 2021 indictment; describes the
phishing-page methodology in plain language.

**13. U.S. Attorney's Office, W.D. Washington, "Member of notorious
international hacking crew sentenced to prison", 9 January 2024.**
<https://www.justice.gov/usao-wdwa/pr/member-notorious-international-hacking-crew-sentenced-prison>
The sentence (3 years, >$5M restitution), the judge's remarks, and the
prosecution's description of the business: data sold on RaidForums,
EmpireMarket and Exploit, ransom threats, 60+ victims April 2020 – July 2021.
Also the source of the court's "$6 million" loss estimate used in the case
study's at-a-glance table.

## Vendor research — methodology visible

**3. Sekoia TDR with Beazley Security, "Gotta breach 'em all! The journey of
ShinyHunters", 1 October 2026.**
<https://www.sekoia.com/blog/gotta-breach-em-all-the-journey-of-shinyhunters>
The backbone of this case study: origins and contested lineage
(TheDarkOverlord → GnosticPlayers → ShinyHunters), the year-by-year narrative,
the 2023 pivot to forum operator, the Snowflake attribution caveat (UNC5537 vs
the brand), the 2025 SLSH merger and division of labour, and first-hand IR from
a 2026 PeopleSoft intrusion. It is also candid about what is disputed — the
InsideDarknet interviews where ShinyHunters and LAPSUS$ both deny SLSH
affiliation are reproduced in the piece, which is exactly the intellectual
honesty students should imitate.
*Caveat:* the snapshot here is truncated in the 2026 section (extractor cap).

**4. Google Threat Intelligence Group, "The Cost of a Call: From Voice Phishing
to Data Extortion", 4 June 2025 (updated August 2025).**
<https://cloud.google.com/blog/topics/threat-intelligence/voice-phishing-data-extortion>
The technical anatomy of UNC6040: IT-support impersonation, the fake Data
Loader connected app, the connection code, Mullvad/Tor infrastructure, the
pivot into Okta and Microsoft 365, and the UNC6240 extortion emails from
`shinycorp@tuta[.]com` / `shinygroup@tuta[.]com`. Google also discloses its own
Salesforce instance was affected — rare and useful for the "it can happen to
the people who write the report" discussion.

**6. Mandiant/GTIG, "ShinyHunters Targets Education Sector with Oracle
PeopleSoft Exploit", 11 June 2026.**
<https://cloud.google.com/blog/topics/threat-intelligence/shinyhunters-targets-education-sector-oracle-exploit>
CVE-2026-35273 (CVSS 9.8, Environment Management), exploited as a zero-day
between 27 May and 9 June 2026; 100+ organisations notified, 68% higher
education; MeshCentral agents in staging; the `fanout.sh` lateral-movement and
defacement script; the DLS listing on 9 June. Source of the PeopleSoft
detection content.

**7. Mandiant/GTIG, "ShinyHunters Renewed Mass Exploitation Campaign Targeting
Oracle PeopleSoft", 25 September 2026.**
<https://cloud.google.com/blog/topics/threat-intelligence/shinyhunters-renewed-mass-exploitation-campaign-targeting-oracle-peoplesoft>
The WAF bypass: `/%50SEMHUB/` instead of `/PSEMHUB/`, because path-string rules
match before decoding while PeopleSoft decodes and routes. Web shells on
dozens of systems across six sectors. The single best example in the case
study of why "we blocked the path" is not mitigation.

## Reporting

**2. Krebs on Security, "Alleged ShinyHunters Members Indicted as
Murder-for-Hire Details Emerge", 21 December 2026.**
<https://krebsonsecurity.com/2026/12/alleged-shinyhunters-members-indicted-as-murder-for-hire-details-emerge/>
Ties the US indictment to the Dutch hearing on the same day: van der Stap's
alleged leadership (March 2025 – September 2026), the murder-for-hire
allegations and targets, the 2023 conviction and cybersecurity employment, the
June 2025 self-doxxing, the TeamPCP betrayal, and the post-arrest succession to
"Rey". Investigative reporting, not a court record — use it for the Dutch
proceedings only alongside the primary indictment for the US case.

**9. Inside Higher Ed, "Instructure Pays Ransom to Canvas Hackers", 11 May
2026.**
<https://www.insidehighered.com/news/tech-innovation/administrative-tech/2026/05/11/instructure-pays-ransom-canvas-hackers>
The Canvas settlement: 275 million users, 8,800+ institutions, "shred logs",
no public price. Also notes the group's links to Penn, Princeton and Harvard
incidents.

**10. CyberScoop, "Instructure claims hackers returned stolen Canvas data
after an extortion standoff", 11 May 2026.**
<https://cyberscoop.com/canvas-instructure-data-theft-extortion-the-com/>
Adds the mechanics: 3.65 TB, 8,809 systems, deadline 6 May, then escalation by
injecting extortion messages into ~330 institutions' login pages, new deadline
12 May, Canvas taken offline. Also the "affiliated with The Com" framing.

**11. Nextgov/FCW, "ShinyHunters claims FBI data theft, demands bureau retract
cyber warning", 22 September 2026.**
<https://www.nextgov.com/cybersecurity/2026/09/shinyhunters-claims-fbi-data-theft-demands-bureau-retract-cyber-warning/416144>
The FBI jobs-site claim and the demand to retract the May PSA. The FBI
acknowledged an outage but did not confirm a breach — treat the scope as
unverified, which is the point of including it.

**14. The Record, "ShinyHunters exploiting workarounds for Oracle PeopleSoft
bug, Mandiant warns", 28 September 2026.**
<https://therecord.media/shinyhunters-cyberattacks-oracle-mandiant>
Independent confirmation of the September PeopleSoft wave and the
encoded-path workaround, useful as a second source for [7].

## Background used but not snapshotted

* Kreb's earlier reporting and BleepingComputer's day-by-day coverage of the
  2024–26 campaigns informed the timeline; both are cited through the sources
  above rather than independently, because their pages blocked automated
  capture (see `sources/NOTICE.md`).
* Google's "UNC5537" Snowflake report and Salesforce's own hardening guidance
  are referenced inside [3] and [4]; read them there first.

## How to cite this case study

If you reuse it in teaching, cite the primary sources, not this README:

> "ShinyHunters case study", SecurityResearch, 2026, compiled from DOJ
> (2026), FBI/IC3 (2025, 2026), Sekoia (2026), Google GTIG (2025, 2026) and
> contemporaneous reporting; snapshots archived at
> `sources/shinyhunters-sources-2026-12-23.zip`.
