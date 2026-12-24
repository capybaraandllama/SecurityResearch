<!--
  title:     Instructure claims hackers returned stolen Canvas data after an extortion standoff
  publisher: CyberScoop
  published: 2026-05-11
  url:       https://cyberscoop.com/canvas-instructure-data-theft-extortion-the-com/
  fetched:   2026-12-23
  kind:      reporting
  note:      snapshot for citation and quotation in this case study;
             copyright remains with the publisher, see NOTICE.md
-->

Skip to main content
OPEN NAVIGATION
Advertisement

Get our latest cybersecurity news first on Google.

CLICK HERE!
CLOSE
CYBERCRIME
Instructure claims hackers returned stolen Canvas data after an extortion standoff
ShinyHunters, a prolific cybercrime group, threatened to leak data from more than 8,800 school systems.

BY
MATT KAPKO

MAY 11, 2026

Listen to this article
0:00
Learn more.
Students with hands raised in classroom. (Klaus Vedfelt/Getty Images)

Instructure, the company behind Canvas, said it reached an agreement with the cybercriminals who threatened to leak a trove of sensitive data they claim was stolen during a prolonged cyberattack on the widely used education tech platform.

Pressure was mounting on the company as widespread outages left schools, students and teachers temporarily unable to access critical data late last week when the company took Canvas offline after the attackers defaced the platform’s login page. By Friday, the company said Canvas — a central hub for K-12 and university coursework, exams, grades and communication — was back online and fully operational. 

ShinyHunters, a decentralized crew of prolific cybercriminals that researchers affiliate with The Com, claimed responsibility for the attack on its data leak site and was attempting to extort the company for an unknown ransom amount. 

Instructure didn’t outright say it paid a ransom, but insisted the agreement provided all necessary assurances. “The data was returned to us. We received digital confirmation of data destruction (shred logs),” the company said in an update Monday.

Advertisement

“We have been informed that no Instructure customers will be extorted as a result of this incident, publicly or otherwise,” the company added. “This agreement covers all impacted Instructure customers, and there is no need for individual customers to attempt to engage with the unauthorized actor.”

The threat group initially set a deadline of May 6 — four days after Instructure previously said the incident was contained — claiming it stole 3.65 terabytes of data spanning 275 million records across 8,809 school systems. 

When that deadline passed without payment, ShinyHunters escalated its pressure on the company by “injecting an extortion message directly into the Canvas login pages of roughly 330 institutions, and pivoted to school-by-school extortion with a current deadline of May 12,” Cynthia Kaiser, senior vice president of Halcyon’s Ransomware Research Center, told CyberScoop.

The additional public pressure prompted Infrastructure to take Canvas offline, disrupting schoolwork and access to critical systems nationwide. 

Instructure CEO Steve Daly apologized over the weekend for the company’s inconsistent communication and deficient public response to the cyberattack. 

Advertisement

“Over the past few days, many of you dealt with real disruption. Stress on your teams. Missed moments in the classroom. Questions you couldn’t get answered. You deserved more consistent communication from us, and we didn’t deliver it. I’m sorry for that,” he said in a statement.

Daly acknowledged that the attack, which remains under investigation aided by CrowdStrike, exposed usernames, email addresses, course names, enrollment information and messages. He insisted that course content, submissions and credentials were not compromised.

The temporary but widespread disruption has spurred broad concern across the education sector as ransomware experts and threat hunters continue to track developments. The cyberattack also caught the attention of lawmakers on Capitol Hill. 

The House Homeland Security Committee on Monday published a letter to Daly seeking a briefing with him or a senior leader at Instructure by May 21. 

“The recurrence of an intrusion within days of an initial breach disclosure, and Instructure’s apparent failure to fully remediate the underlying vulnerabilities during that window, raise serious questions about the company’s incident response capabilities and its obligations to the institutions and individuals whose data it holds,” House Homeland Security Chairman Andrew Garbarino, R-N.Y., wrote in the letter to Daly.

Advertisement

The committee wants to learn more about the “circumstances of both intrusions, the the nature and volume of data accessed, the steps Instructure has taken and is taking to contain the threat and notify affected institutions, and the adequacy of the company’s coordination with federal law enforcement and the Cybersecurity and Infrastructure Security Agency,” he added. 

CISA did not describe the extent of its involvement in Instructure’s response. “CISA is aware of a potential cyber incident affecting Canvas. As the nation’s cyber defense agency, we provide voluntary support and cybersecurity services to organizations in responding to and recovering from incidents,” Chris Butera, the agency’s acting executive assistant director for cybersecurity, said in a statement.

Instructure’s timeline of the attack has changed and remains incomplete. The company said it first detected unauthorized activity in Canvas on April 29 and immediately revoked the attacker’s access and initiated an incident response. Researchers not directly involved with the formal investigation said ShinyHunters gained access to Canvas at least a few days earlier.

The follow-on malicious activity on May 7 — the defacement of public login pages — was tied to the same incident, the company said. 

“We have since confirmed that the unauthorized actor carried out this activity by exploiting an issue related to our Free-For-Teacher accounts. This is the same issue that led to the unauthorized access the prior week. As a result, we have made the difficult decision to temporarily shut down Free-For-Teacher accounts,” the company said in an updated post about the incident.

Advertisement

Instructure did not answer questions about the vulnerability or explain how attackers intruded its systems. The company said it also revoked privileged credentials and access tokens for affected systems, rotated internal keys, restricted token creation pathways, and deployed additional security controls and monitoring.

Canvas is fully operational and safe to use, the company said, adding that CrowdStrike has reviewed known indicators of compromise and “found no evidence that the threat actor currently has access to the platform.”

Access still remains spotty and unavailable for some Canvas users as school districts restore the platform in phases after conducting their own internal checks.

Halcyon published an alert about the attack Friday, including a screenshot of the message that some school staff, guardians and students encountered before Instructure took the learning management system offline.

ShinyHunters is a notorious data theft extortion group that previously hit major cloud platforms, including Salesforce and Snowflake, via voice phishing, credential theft and supply-chain attacks. 

Advertisement

Education is a recurring and consistent target for cybercriminals, accounting for more than 250 ransomware attacks globally last year, according to Halcyon. 

Yet, the scope of the attack on Canvas “makes this one of the largest single education-sector exposures we’ve tracked,” Kaiser said.

“By compromising a shared platform used across thousands of schools, ShinyHunters hit the entire education sector in one move, which is the same playbook Clop ran against Oracle EBS customers last fall,” she added. “Among 2026 incidents against critical infrastructure, this is at or near the top for education-sector impact, and it highlights a trend of third-party software vendors now being part of an attack surface, and causing cascading effects across an entire sector.”

Cybersecurity professionals focused on ransomware and data theft extortion consistently encourage victims to not pay ransoms, but they also often acknowledge that companies have to make tough decisions based on their own interests and the security of their customers or users caught up in the aftermath.

Allison Nixon, chief research officer at Unit 221B, said the threat group claiming responsibility for the attack should not be trusted. 

Advertisement

“They are claiming they will delete the data after they are paid, and if they are not paid that they will leak the data,” she told CyberScoop. “This is in line with the past data extortion scams run by the same and related Com actors, who have made false statements to victims and to the public in the past.”


Instructure acknowledged that its agreement with the attackers isn’t ironclad. “While there is never complete certainty when dealing with cybercriminals, we believe it was important to take every step within our control to give customers additional peace of mind, to the extent possible,” the company said.

Daly — a longtime security executive who was previously CEO at Ivanti — ended his mea culpa with a pledge to improve communications and provide a summary of a forensics report soon.

“Last week, we made a call to get the facts right before speaking publicly. That instinct isn’t wrong, but we got the balance wrong. We focused on fact-finding and went quiet when you needed consistent updates. You’ve been clear about that, and it’s fair feedback. We will change that moving forward,” he said. 

“Rebuilding trust takes time,” Daly added. “We’re going to earn it back through consistent action and honest communication.”

Advertisement

Update: May 12, 11:00 am: This story has been updated to reflect that Instructure announced they have reached a deal with ShinyHunters.

Written by Matt Kapko
Matt Kapko is a reporter at CyberScoop, covering cybercrime, software defects and the root causes of cyberattacks. The lifelong Californian has more than 25 years of experience in journalism. Drop Matt an email at matt.kapko@cyberscoop.com.
In This Story
RANSOMWARE
CROWDSTRIKE
CYBERCRIME
HOUSE HOMELAND SECURITY COMMITTEE
CYBERSECURITY AND INFRASTRUCTURE SECURITY AGENCY (CISA)
CISA
UNIT 221B
HALCYON
THE COM
INSTRUCTURE
CANVAS
SHARE
More Scoops 
Federal law enforcement agents from Homeland Security Investigations and FBI guard a high school football game at Cardozo Education Campus in Washington, D.C., September 12, 2025. A cybercriminal group known as ShinyHunters is claiming to have stolen data on every FBI agent. (Photo by Astrid Riecken For The Washington Post via Getty Images)
ShinyHunters trades financial extortion for a reckless war of ego with the FBI
Cybercrime experts are stunned as ShinyHunters risks agent safety and intense federal heat in a bizarre attempt to force the retraction of an agency advisory.
BY MATT KAPKO
The headquarters of the Federal Bureau of Investigation on August 16, 2022, in Washington. (Matt McClain/The Washington Post via Getty Images)
ShinyHunters claims attack on FBI exposes almost all agents
BY MATT KAPKO
McKesson office building in San Francisco. California. (Getty Images)
McKesson copes with fallout from data theft extortion attack
BY MATT KAPKO
The Canvas breach proved that prevention is no longer enough
BY RISHI KAUSHAL
Two new extortion crews are speedrunning the Scattered Spider playbook
BY MATT KAPKO
Latest Podcasts
 Nick Andersen’s roadmap for a more resilient CISA
 Pumps, People, and Packets: Defending water systems from cyber threats
 Why you should (and shouldn’t) freak out about ARTEX
 The long, long week for cryptographers
Government
AI agents are accelerating cyberattacks against states. Can they keep up?
Senate GOP signals Davies’ nomination for national cyber director is dead
Vibecoding comes to the mercenary spyware business
ESET identifies new wiper malware targeting Israeli critical infrastructure
Technology
Finland sounds alarm over Russian spies targeting Signal users
Cyber experts, Democrats accuse feds of being asleep at the wheel on AI hacks
Advocates press Congress to include Stop CSAM Act in defense bill
Meta debuts WhatsApp scam alerts, powered by machine learning
Threats
Iranian espionage campaign targeting academics, former officials tracks alongside war
Justice, Treasury strike out at Southeast Asia scam compound abetters
Akira ransomware gang's infrastructure seized in 12-country crackdown
Microsoft issues an emergency IIS patch two days after Patch Tuesday
Policy
Section 702 spying powers re-upped temporarily, with some changes and an uncertain future
Four states sued AI companies, citing 'reckless' agentic hacking spree
House Rules tees up full vote on NDAA, FISA renewal
Inspector General validates USPS whistleblower allegations on mail ballots
Advertisement
ABOUT US
CYBERSCOOP
FEDSCOOP
DEFENSESCOOP
AISCOOP
STATESCOOP
EDSCOOP
NEWSLETTERS
ADVERTISE WITH US
AD SPECS
(202) 887-8001
HELLO@CYBERSCOOP.COM
FB
TW
LINKEDIN
IG
YT
CLOSE AD
Continue to CyberScoop
