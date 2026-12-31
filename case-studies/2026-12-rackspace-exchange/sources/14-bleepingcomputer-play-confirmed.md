# 14-bleepingcomputer-play-confirmed.md

- url: https://www.bleepingcomputer.com/news/security/rackspace-confirms-play-ransomware-was-behind-recent-cyberattack/
- publisher: BleepingComputer
- published: 2023-01
- retrieved: 2026-12-31
- snapshot: Reporting the confirmation of Play and the OWASSRF entry point.

---

# Rackspace confirms Play ransomware was behind recent cyberattack

![Rackspace](https://www.bleepstatic.com/content/hl-images/2022/12/03/Rackspace_headpic.jpg)

Texas-based cloud computing provider Rackspace has confirmed that the Play ransomware operation was behind a recent cyberattack that took down the company's hosted Microsoft Exchange environments.

This follows a [report](https://www.bleepingcomputer.com/news/security/ransomware-gang-uses-new-microsoft-exchange-exploit-to-breach-servers/) last month by cybersecurity firm Crowdstrike, which detailed a new exploit used by the ransomware group to compromise Microsoft Exchange servers and gain access to a victim's networks.

The exploit (dubbed OWASSRF) allowed the attackers to bypass [ProxyNotShell URL rewrite mitigations](https://www.bleepingcomputer.com/news/security/microsoft-updates-mitigation-for-proxynotshell-exchange-zero-days/) provided by Microsoft by likely targeting a critical flaw ([CVE-2022-41080](https://msrc.microsoft.com/update-guide/en-US/vulnerability/CVE-2022-41080)) that allows remote privilege escalation on Exchange servers.

[![image](https://www.bleepstatic.com/c/w/IR-Starter-Pack_970.jpg)](https://www.wiz.io/lp/incident-response-starter-pack?utm_source=bleepingcomputer&utm_medium=display&utm_campaign=FY27Q2_INB_FORM_Incident-Response-Starter-Pack&sfcid=701Vh00000eloAWIAY&utm_term=FY27Q4-bleepingcomputer-article-970x250-Dec&utm_content=Incident-Response-Bundle)

They also managed to gain remote code execution on vulnerable servers by abusing [CVE-2022-41082](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2022-41082), the same bug exploited in ProxyNotShell attacks.

While Crowdstrike didn't name the victim in their report, Rackspace officials have revealed in recent [local media interviews](http://www.expressnews.com/business/local/article/Rackspace-identifies-group-behind-ransomware-17683220.php) and emails to BleepingComputer that the OWASSRF exploit was found on its network and Play ransomware was behind last month's ransomware attack.

"We are now highly confident that the root cause in this case pertains to a zero-day exploit associated with CVE-2022-41080. See a recent [blog](https://www.crowdstrike.com/blog/owassrf-exploit-analysis-and-recommendations/) by CrowdStrike for more information. Microsoft disclosed CVE-2022-41080 as a privilege escalation vulnerability and did not include notes for being part of a Remote Code Execution chain that was exploitable," Karen O'Reilly-Smith, Rackspace's Chief Security Officer, told BleepingComputer.

"We thank CrowdStrike for their thorough work in discovering this zero-day exploit during the course of this investigation and will be sharing more detailed information with our customers and peers in the security community so that, collectively, we can all better defend against these types of exploits in the future."

Since the attack was discovered, Rackspace has provided customers free licenses to migrate their email from its Hosted Exchange platform to Microsoft 365.

The company is also working on providing affected users' with [download links to their mailboxes](https://www.rackspace.com/hosted-exchange-incident-data-recovery-resources) (containing Hosted Exchange email data before December 2) through its customer portal via an automated queue.

"We are proactively notifying customers for whom we have recovered greater than 50% of their mailboxes," the company [said](https://status.apps.rackspace.com/index/viewincidents?group=2) on the incident report page.

"We are still working meticulously to upload the remaining data into the portal. Once available for download, the PST files will be available through the customer portal for 30 days."

## Defend Exchange servers against Play ransomware attacks

CrowdStrike said the OWASSRF exploit was used to drop remote access tools such as Plink and AnyDesk on Rackspace-compromised servers.

BleepingComputer also found that Play ransomware tooling found online by researchers also contains the ConnectWise remote administration software, which will likely be deployed in attacks.

All organizations with on-premises Microsoft Exchange servers on their network are advised to apply the latest Exchange security updates immediately (with November 2022 being the minimum patch level) or disable Outlook Web Access (OWA) until they can apply patches for CVE-2022-41080.

[The Play ransomware operation](https://www.bleepingcomputer.com/tag/play/) was first spotted in June 2022, after the first victims began reaching out for help in the [BleepingComputer forums](https://www.bleepingcomputer.com/forums/t/773651/play-ransomware-play-support-topic/).

Since its launch, dozens of victims have uploaded ransom notes and samples to the ID Ransomware platform to identify what ransomware was used to encrypt their files.

![Play ransomware activity](https://www.bleepstatic.com/images/news/u/1109292/2023/Play%20ransomware%20activity%20August%20January.png)

Unlike most ransomware operations, Play gang affiliates use email as a negotiation channel and will not provide victims with a link to a Tor negotiations page within ransom notes dropped on encrypted systems.

However, they are stealing data from their victims' networks before deploying ransomware payloads and will threaten to leak it online if the ransom is not paid.

Recent Play ransomware victims include the [German H-Hotels hotel chain](https://www.bleepingcomputer.com/news/security/play-ransomware-claims-attack-on-german-hotel-chain-h-hotels/), [Argentina's Judiciary of Córdoba](https://www.bleepingcomputer.com/news/security/argentinas-judiciary-of-c-rdoba-hit-by-play-ransomware-attack/), and the [Belgium city of Antwerp](https://www.bleepingcomputer.com/news/security/play-ransomware-claims-attack-on-belgium-city-of-antwerp/).

## [3,000 AI builds later, ask us anything](https://www.tines.com/webinars/we-gave-every-team-the-freedom-to-build-with-ai-ask-us-anything/?utm_source=BleepingComputer&utm_medium=paid_media&utm_content=ROS-in-article-banner-0112)

On December 15th, join Eoin Hinchy, our co-founder and CEO; Martin Moroney, our Head of AI Transformation; and Christina Troy, our Sr. Manager, IT for an open conversation about what worked, what didn't, and what we learned along the way.

Bring your questions and get candid insights!

[Register and ask your question](https://www.tines.com/webinars/we-gave-every-team-the-freedom-to-build-with-ai-ask-us-anything/?utm_source=BleepingComputer&utm_medium=paid_media&utm_content=ROS-in-article-banner-0112)