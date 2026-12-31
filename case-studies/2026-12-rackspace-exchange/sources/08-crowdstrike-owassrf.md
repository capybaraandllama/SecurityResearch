# OWASSRF: CrowdStrike Identifies New Exploit Method for Exchange Bypassing ProxyNotShell Mitigations

- url: https://www.crowdstrike.com/en-us/blog/owassrf-exploit-analysis-and-recommendations
- publisher: CrowdStrike
- published: 2022-12-20
- retrieved: 2026-12-31
- snapshot: Vendor research on the OWASSRF exploit chain that Rackspace named as the root cause.

---

# OWASSRF: CrowdStrike Identifies New Exploit Method for Exchange Bypassing ProxyNotShell Mitigations
* CrowdStrike recently discovered a new exploit method (called OWASSRF) consisting of CVE-2022-41080 and CVE-2022-41082 to achieve remote code execution (RCE) through Outlook Web Access (OWA).
The new exploit method bypasses URL rewrite mitigations for the `Autodiscover` endpoint provided by Microsoft in response to [ProxyNotShell](https://www.crowdstrike.com/en-us/blog/patch-tuesday-analysis-november-2022/) .
* The discovery was part of recent CrowdStrike Services investigations into several Play ransomware intrusions where the common entry vector was confirmed to be Microsoft Exchange.

...

CrowdStrike Services recently investigated several Play ransomware intrusions where the common entry vector was suspected to be the Microsoft Exchange ProxyNotShell vulnerabilities CVE-2022-41040 and CVE-2022-41082. In each case, CrowdStrike reviewed the relevant logs and determined there was no evidence of exploitation of CVE-2022-41040 for initial access.

...

A typical web request to the frontend to exploit the SSRF vulnerability on CVE-2022-41040 involves some variation of path confusion that references the `Autodiscover` endpoint as shown below: The backend request for a typical ProxyNotShell exploitation is shown below: Once the PowerShell remoting service can be reached, the second step involves vulnerability CVE-2022-41082 being
exploited in order to execute arbitrary commands.
A typical log entry showing access to the PowerShell backend is detailed in the Remote PowerShell HTTP logs, located in `C:\Program Files\Microsoft\Exchange Server\V15\Logging\CmdletInfra\Powershell-Proxy\Http\` , such as in the example below: ## New Exploit Method Discovery CrowdStrike incident responders discovered Remote PowerShell logs similar to log entries for ProxyNotShell
exploitation to gain initial access, suggesting the attacker leveraged Remote PowerShell.
An example of these log entries can be found below: By correlating the user, IP address and `cafeReqId` GUID from the Remote PowerShell HTTP logs to the Exchange frontend, CrowdStrike found a `POST` request using the `mastermailbox@outlook.com` mailbox to the following OWA URL, `https://{exchange_host}/owa/{email_address>/powershell` , corresponding to the IIS log entry below: The

...

CrowdStrike incident responders found that renamed Plink and AnyDesk executable creation timestamps on affected backend Exchange servers were closely correlated with PowerShell execution events in the Remote PowerShell logs, indicating the threat actor leveraged the newly discovered exploit chain to drop other tooling for persistent access to the affected Exchange servers.

...

Simultaneously, a threat researcher outside of CrowdStrike discovered an attacker’s tooling via an open repository, downloaded all of the tools, and made them available through a MegaUpload link in a Twitter post. ² The leaked tooling included a Python script, `poc.py` , that when executed led CrowdStrike researchers to replicate the logs generated in recent Play ransomware attacks.
The code works in two steps. The first step is the previously unknown OWA exploit technique, as seen in the snippet of the threat actor exploit code in Figure 2. [](https://www.crowdstrike.com/content/dam/crowdstrike/www/en-us/wp/2022/12/Picture1a.png) Figure 2.
Excerpt of threat actor’s tooling leveraging the OWA technique (click to enlarge) This first step provides a SSRF equivalent to the `Autodiscover` technique used in ProxyNotShell exploitation. The second step is simply the same exploit used in the second step of ProxyNotShell, allowing code execution through PowerShell remoting.
CrowdStrike researchers replicated the exploit method attack on Exchange systems that had not received the November 8, 2022 patch KB5019758, but could not replicate the attack on systems that had received that patch. There were two (2) privilege escalation vulnerabilities corrected in the patch.
The first, CVE-2022-41123, has been revealed by ZDI to be DLL hijacking ³ due to the loading of a non-existent component by a privileged executed command.
The second, CVE-2022-41080, has not been publicly detailed but its CVSS score of 8.8 is the same as CVE-2022-41040 used in the ProxyNotShell exploit chain, and it has been marked “exploitation more likely.” Based on these findings, CrowdStrike assesses it is highly likely that the OWA technique employed is in fact tied to CVE-2022-41080.

...

Difference between ProxyNotShell and the new OWASSRF exploit method (click to enlarge) ### New Exploit Method Bypasses Microsoft Mitigations for ProxyNotShell To prevent ProxyNotShell exploitation on older Microsoft Exchange servers, Microsoft released a blog ⁴ advocating for a custom `rewrite rule` inside the Microsoft IIS server supporting Exchange.

...

## CrowdStrike Recommendations * Organizations should apply the November 8, 2022 patches for Exchange to prevent exploitation since the URL rewrite mitigations for ProxyNotShell are not effective against this exploit method.
* If you cannot apply the KB5019758 patch immediately, you should disable OWA until the patch can be applied.
* Follow Microsoft recommendations to disable remote PowerShell for non-administrative users where possible.
* Deploy advanced endpoint detection and response (EDR) tools to all endpoints to detect web services spawning PowerShell or command line processes.
CrowdStrike Falcon will detect the OWASSRF exploit method described in this blog, and will block the method if the prevention setting for `Execution Blocking > Suspicious Processes` is applied.
* Monitor Exchange servers for signs of exploitation visible in IIS and Remote PowerShell logs [using this script developed by CrowdStrike Services](https://github.com/CrowdStrike/OWASSRF) .
* Consider application-level controls such as web application firewalls.
* Ensure X-Forwarded-For header is configured to log true external IP addresses for request to proxied services.

...

## Additional Resources * _Read about adversaries tracked by CrowdStrike in 2021 in the [2022 CrowdStrike Global Threat Report](https://www.crowdstrike.com/en-us/resources/reports/global-threat-report/) and in the [2022 Falcon OverWatch™ Threat Hunting Report](https://www.crowdstrike.com/en-us/resources/reports/overwatch-threat-hunting-report/) ._
* _[Watch an introductory video](https://www.youtube.com/watch?v=oAGUHgtf7c8) on the CrowdStrike Falcon ® console and [register for an

...

## Endnotes 1. _https://learn.microsoft.com/en-us/exchange/architecture/architecture?view=exchserver-2019_
### Ready to protect your business?
Try CrowdStrike free today
[Start free trial](https://www.crowdstrike.com/products/trials/try-falcon-prevent)