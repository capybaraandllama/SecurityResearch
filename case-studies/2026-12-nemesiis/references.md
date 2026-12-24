# References — annotated

Ordered by how much of this case study depends on them. Everything below was
read in full; quotations in the case study are verbatim from these sources.

## Primary (author, vendor, national CERT)

**1. Adam Kues, "NemesIIS: The Path to RCE in Microsoft IIS", Searchlight
Cyber, 9 December 2026.**
<https://www.slcyber.io/research/nemesiis-writeup>
The source of the whole chain: the three gadgets, the exact request, the
`IsSuspiciousPhysicalPath` code, the `savedQuery` state machine, the
`GenerateLinePragmaStart` snippet, and the reason WinSxS `default.aspx` is the
landing page. Published in full only after a public PoC appeared. Read this
first; everything else is commentary or telemetry.

**2. MSRC, "CVE-2026-142748 — .NET Framework Remote Code Execution
Vulnerability".**
<https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-142748>
CVSS vector (9.8 / 9.1), the per-OS KB table and fixed build numbers
(4.8.4813.0, 4.8.9366.0, 4.8.10011.0), and the statement that .NET 5+/.NET Core
are unaffected. The KB numbers in the lab guide come from here.

**3. Microsoft Security Blog, "Critical ASP.NET and IIS vulnerabilities:
Exploitation, mitigation, and Microsoft guidance", 11 December 2026, updated
15 December.**
<https://www.microsoft.com/en-us/security/blog/2026/12/11/critical-asp-net-iis-vulnerabilities-exploitation-mitigation-microsoft-defender-guidance/>
The worm disclosure, ARTEX attribution, `w3wp.exe → vbc.exe → cmd.exe`
process chain, machine-key theft guidance, the `targetFramework` /
`urlLinePragmas` hardening advice, and hunting queries. Also the clearest
statement that a reboot is required and that `iisreset` is not enough.

**4. CISA, "Critical Vulnerabilities Impacting ASP.NET and .NET Framework
Require Immediate Patching", 10 December 2026.**
<https://www.cisa.gov/news-events/alerts/2026/12/10/critical-vulnerabilities-impacting-aspnet-and-net-framework-require-immediate-patching>
KEV dates (9 and 10 December), affected framework list, and the
"review logs for encoded quotation marks and Unicode line separators in URL
paths" instruction that the detection rules implement.

**5. CERT-EU Security Advisory 2026-024.**
<https://cert.europa.eu/publications/security-advisories/2026-024>
European view of the same three CVEs (including IIS2Bleed), useful for showing
students that national CERTs converge on the same actions with different
wording.

## Analysis and telemetry

**6. VulnCheck, "CVE-2026-142748: Microsoft .NET Framework RCE Analysis".**
<https://www.vulncheck.com/blog/cve-2026-142748-nemesiis>
Root-cause analysis plus the simpler public PoC variant that needs an
existing VB page (`/..%20/v.aspx`), the exposure counts (≈2.2 M internet-facing
IIS-ish hosts, 245 k advertising ASP.NET 4.0), and the honest limits of remote
fingerprinting: patch level is not visible.

**7. Huntress, "Exploitation of NemesIIS targets IIS servers running
ASP.NET", updates 1–9, 9–15 December 2026.**
<https://www.huntress.com/blog/nemesiis-exploitation-iis-aspnet>
The best incident telemetry: server counts over time (3,247 → 3,722), the
compiler-only alerting on Exchange, the `.sorry` ransomware chain
(MSBuild + `CodeTaskFactory` + AES-GCM), machine-key theft, and the fact that
unpatched hosts released from quarantine were re-compromised in 5–15 minutes.
Their honeypot screenshot is the direct inspiration for the sensor lab.

**8. Cisco Talos, "CVE-2026-142748 (NemesIIS) and CVE-2026-145705
(IIS2Bleed)", 9–10 December 2026.**
<https://blog.talosintelligence.com/cve-2026-142748-nemesiis-exploitation>
Post-exploitation command lines (with the `NEMESIIS-END` markers that make
attribution easy), the certutil-decoded webshell, machine-key extraction
PowerShell, Snort SIDs 67593/67594/67595 and 301786/301787. This is where the
IOC section of the case study comes from.

**9. Rapid7, Metasploit module `exploit/windows/iis/iis_nemesiis`.**
<https://www.rapid7.com/db/modules/exploit/windows/iis/iis_nemesiis/>
Independent confirmation of the preconditions and the two-400s-means-patched
heuristic; also useful for the "two 400 responses" detail when students test a
patched host.

**10. Elastic Security Labs, "Beyond the exploit: hunting NemesIIS
post-exploitation".**
<https://elastic.co/security-labs/threat-command/nemesiis-post-exploitation-hunting-iis>
Hunting queries and post-exploitation patterns from a different telemetry
vendor; good cross-check that the process chain is consistent across estates.

## Public tooling

**11. AabyssZG, `NemesIIS-CVE-2026-142748` (MIT).**
<https://github.com/AabyssZG/NemesIIS-CVE-2026-142748>
A full working exploit with `check`/`exec` modes, a WinSxS candidate list and a
useful troubleshooting table (400/403/404/500/302). The request-construction
mathematics in this repo's check-only PoC (dots count, `pathinfo_depth =
1 + dots + components + 1`, decoded-segment length limit) was derived from
this implementation and from the write-up. Not redistributed here; the course
PoC is deliberately limited to proving execution.

## Background on the same plumbing

**12. Soroush Dalili, "Cookieless DuoDrop: IIS auth bypass and app pool
privesc in ASP.NET Framework (CVE-2023-36899)".**
<https://soroush.me/blog/cookieless-duodrop-iis-auth-bypass-app-pool-privesc-in-asp-net-framework-cve-2023-36899>
Why `(S(...))` / `(X(...))` keep producing vulnerabilities: the filter is
enabled by default and its path rewriting is full of implicit assumptions.

**13. PT SWARM, "Source code disclosure in ASP.NET apps".**
<https://ptswarm.com/blog/source-code-disclosure-in-asp-net-apps/>
The `pathInfoLength` / `pathTranslated` confusion that also appears in the
NemesIIS write-up as a stepping stone. Shows students that today's RCE is
usually yesterday's information disclosure, re-chained.

**14. Microsoft, "All about httpRuntime targetFramework".**
<https://devblogs.microsoft.com/dotnet/all-about-httpruntime-targetframework/>
Essential background for §3.2: why `targetFramework` selects behavioural
quirks (including legacy path handling) independently of the installed
Framework version. Without this, "target 4.5 on a 4.8 runtime" looks like a
mistake rather than a deliberate compatibility choice.

---

## What is *not* sourced here

* No claim about the identity or motivation of the actors beyond what
  Microsoft and Huntress published (ARTEX, opportunistic scanning, commodity
  follow-on).
* The 12–13 hour disclosure-to-exploitation interval appears in secondary
  reporting (Artemis Security, SlashNext summaries); the primary timeline in
  this repo is built from MSRC's release date, VulnCheck's canary timestamp
  and Huntress's first-observation time.
* WinSxS directory names are build-specific and are enumerated in the lab, not
  guessed from a list.
