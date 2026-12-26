<!--
url: https://krebsonsecurity.com/2014/02/target-hackers-broke-in-via-hvac-company/
publisher-title: Target Hackers Broke in Via HVAC Company – Krebs on Security
kind: reporting
published: 2014-02-05
retrieved: 2026-12-26
note: text snapshot taken through a reader; navigation and images stripped, wording unchanged.
-->

# Target Hackers Broke in Via HVAC Company – Krebs on Security
URL: https://krebsonsecurity.com/2014/02/target-hackers-broke-in-via-hvac-company/
Published: 2014-02-05

Target Hackers Broke in Via HVAC Company – Krebs on Security

# Target Hackers Broke in Via HVAC Company

 February 5, 2014 268 Comments 

Last week, Target told reporters at The Wall Street Journal and Reuters that the initial intrusion into its systems was traced back to network credentials that were stolen from a third party vendor. Sources now tell KrebsOnSecurity that the vendor in question was a refrigeration, heating and air conditioning subcontractor that has worked at a number of locations at Target and other top retailers.

Sources close to the investigation said the attackers first broke into the retailer’s network on Nov. 15, 2013 using network credentials stolen from Fazio Mechanical Services, a Sharpsburg, Penn.-based provider of refrigeration and HVAC systems.

Fazio president Ross Fazio confirmed that the U.S. Secret Service visited his company’s offices in connection with the Target investigation, but said he was not present when the visit occurred. Fazio Vice President Daniel Mitsch declined to answer questions about the visit. According to the company’s homepage, Fazio Mechanical also has done refrigeration and HVAC projects for specific Trader Joe’s, Whole Foods and BJ’s Wholesale Club locations in Pennsylvania, Maryland, Ohio, Virginia and West Virginia.

Target spokeswoman Molly Snyder said the company had no additional information to share, citing a “very active and ongoing investigation.”

It’s not immediately clear why Target would have given an HVAC company external network access, or why that access would not be cordoned off from Target’s payment system network. But according to a cybersecurity expert at a large retailer who asked not to be named because he did not have permission to speak on the record, it is common for large retail operations to have a team that routinely monitors energy consumption and temperatures in stores to save on costs (particularly at night) and to alert store managers if temperatures in the stores fluctuate outside of an acceptable range that could prevent customers from shopping at the store.

“To support this solution, vendors need to be able to remote into the system in order to do maintenance (updates, patches, etc.) or to troubleshoot glitches and connectivity issues with the software,” the source said. “This feeds into the topic of cost savings, with so many solutions in a given organization. And to save on head count, it is sometimes beneficial to allow a vendor to support versus train or hire extra people.”

CASING THE JOINT

Investigators also shared additional details about the timeline of the breach and how the attackers moved stolen data off of Target’s network.

Sources said that between Nov. 15 and Nov. 28 (Thanksgiving and the day before Black Friday), the attackers succeeded in uploading their card-stealing malicious software to a small number of cash registers within Target stores.

Those same sources said the attackers used this time to test that their point-of-sale malware was working as designed.

By the end of the month — just two days later — the intruders had pushed their malware to a majority of Target’s point-of-sale devices, and were actively collecting card records from live customer transactions, investigators told this reporter. Target has said that the breach exposed approximately 40 million debit and credit card accounts between Nov. 27 and Dec. 15, 2013.

DATA DROPS

While some reports on the Target breach said the stolen card data was offloaded via FTP communications to a location in Russia, sources close to the case say much of the purloined financial information was transmitted to several “drop” locations.

These were essentially compromised computers in the United States and elsewhere that were used to house the stolen data and that could be safely accessed by the suspected perpetrators in Eastern Europe and Russia.

For example, card data stolen from Target’s network was stashed on hacked computer servers belonging to a business in Miami, while another drop server resided in Brazil.

Investigators say the United States is currently requesting mutual legal assistance from Brazilian authorities to gain access to the Target data on the server there.

It remains unclear when the dust settles from this investigation whether Target will be liable for failing to adhere to payment card industry (PCI) security standards, violations that can come with hefty fines.

Avivah Litan, a fraud analyst with Gartner Inc., said that although the current PCI standard (PDF) does not require organizations to maintain separate networks for payment and non-payment operations (page 7), it does require merchants to incorporate two-factor authentication for remote network access originating from outside the network by personnel and all third parties — including vendor access for support or maintenance (see section 8.3).

In any case, Litan estimates that Target could be facing losses of up to $420 million as a result of this breach, including reimbursement associated with banks recovering the costs of reissuing millions of cards; fines from the card brands for PCI non-compliance; and direct Target customer service costs, including legal fees and credit monitoring for tens of millions of customers impacted by the breach.

Litan notes these estimates do not take into account the amounts Target will spend in the short run implementing technology at their checkout counters to accept more secure chip-and-PIN credit and debit cards. In testimony before lawmakers on Capitol Hill yesterday, Target’s executive vice president and chief financial officer said upgrading the retailer’s systems to handle chip-and-PIN could cost $100 million.

Target may be able to cover some of those costs through a mesh network of business insurance claims. According to a Jan. 19 story at businessinsurance.com, Target has at least $100 million of cyber insurance and $65 million of directors and officers liability coverage.

Update, Feb. 6, 3:33 p.m. ET: Fazio Mechanical Services just issued an official statement through a PR company, stating that its “data connection with Target was exclusively for electronic billing, contract submission and project management.” Their entire statement is below:

> Fazio Mechanical Services, Inc. places paramount importance on assuring the security of confidential customer data and information. While we cannot comment on the on-going federal investigation into the technical causes of the breach, we want to clarify important facts relating to this matter:
> 
> – Fazio Mechanical does not perform remote monitoring of or control of heating, cooling and refrigeration systems for Target.
> 
> – Our data connection with Target was exclusively for electronic billing, contract submission and project management, and Target is the only customer for whom we manage these processes on a remote basis. No other customers have been affected by the breach.
> 
> – Our IT system and security measures are in full compliance with industry practices.
> 
> Like Target, we are a victim of a sophisticated cyber attack operation. We are fully cooperating with the Secret Service and Target to identify the possible cause of the breach and to help create proactive initiatives that will further enhance the security of client/vendor connections making them less vulnerable to future breaches.

 This entry was posted on Wednesday 5th of February 2014 01:52 PM 

## 268 thoughts on “ Target Hackers Broke in Via HVAC Company” 

1. Tom Fiorillo February 9, 2014 

Some of the HVAC monitoring software uses an older version of Java. The software does not appear to be well updated. Also, it is not uncommon for companies to just connect their HVAC equipment to the rest of their network. Best practice for any SCADA system would be to have it on a separate network, or on a dial back system. I guess the hackers had to decide whether to mess with Target’s HVAC system or steal millions of credit cards, not much of decision.
2. JJ February 9, 2014 

The HVAC company said that they did not manage HVAC systems for Target. They had a login for project management, contracts and related issues. http://faziomechanical.com/Target-Breach-Statement.pdf

It does say “data connection” but does not specify what type. A much earlier post claimed it was an RDP connection without specifying where the knowledge came from. That would make a lot more sense than a dedicated private line or a site-to-site VPN for the activities Fazio mentioned.

Way too many companies, large and small, just allow RDP directly on the Internet “because it’s encrypted by default” (at least in Server 2008 and later). If it’s a domain-joined computer, as it almost certainly would be, it now comes down to how they kept domain separated from the others and how they kept that remote connection separated (and how well it was patched and monitored). The mere fact that a computer is domain-joined reveals the name of the domain in the login dialog box.

Best guess for a company with around 2,000 locations and 360,000+ employees is it got dumped on a network segmented from the payment network but with wide access to their internal corporate network. That would remove the PCI 2-factor requirement and allow that RDP server to access the other AD resources it needs to perform its intended functions.

This is one of the reasons why PCI 3.0 now requires a formal pen test to prove segmentation as opposed to a cursory review of the administrative controls.

A classic PCI whitepaper from a QSA talks about how they owned the entire internal network from the Internet via a pen test undetected and in short order but found the PCI zone bullet-proof. Nothing they did would allow them to break-in and almost everything they tried generated an alert., unlike the internal network. Separate accounts, separate AD forest, you name it, they did it right.

Until the tester said to himself “Self, what are the chances they used the same admin login usernames and passwords in the PCI zone as they did for their internal systems?”

Game over and without any alerting because it was a successful attempt and not a failed one.

1. Rex March 2, 2014 

Hi JJ, Could you please point me to that “A classic PCI whitepaper from a QSA” , if it is in public domain? thank you Rex
3. JJ February 9, 2014 

With regards to the comments about whether yet another security product could have detected the intrusion I have two observations. These are not directed at the posters so please do not take offense. 

1. If you think technology can fix security, you don’t understand technology and you don’t understand security.

2. The root cause of a security incident is rarely about the technology and almost always about the implementation.

If you think these two observations are directed at you and you are either a security technology salesperson or non-technical manager running a technical function, you might be correct. 🙂

1. TheHumanDefense February 9, 2014 

JJ, Your statement should be on every security teams portal across the nation. If I agreed with you anymore I might think your a brother of another mother. My business cards have this printed on the back: “security is not a technical solution, it’s a human resolution.” Let’s just understand Humans are in everything we do. Automation exists because humans make it so.
4. T.B. Fitzgerald February 10, 2014 

I am not confident in what Avivah Litan states regarding PCI applicability, though her statement may have been taken out of context. Take a look at requirement 7 and 8 of the referenced PCI document; requirement 9 is applicable in a sense albeit it is regarding physicals access. Anyone who has done PCI DSS for an ASV (Approved Scanning Vendor) has read this document at least once in its entirety and references it often during certification and scans. Moving on, these requirements in PCI DSS (and other regulatory compliances) are difficult for an ASV to audit simply because a vendors word may be the only verification that is possible. We can make speculations and do finger pointing but ultimately it is the responsibility of the vendor to monitor and audit their own network and the individuals that have access.
5. Brent February 10, 2014 

Hi Brian, 

I really enjoy your blog! Thank you so much for all of the hard work and investigation!

I had an ancillary question to this Target breach that concerns me. I haven’t done enough research, but this is possibly where a number of the accounts may have been sourced.

After visiting Target yesterday, I became concerned after they scanned the back of my drivers license (which I believe is called a pdf417 barcode to comply with the Real ID Act). They did this because I did not have a receipt for my return. I understand that they are tracking individuals for fraud purposes, but why is all of the information on the license required? 

I asked the employees about the scan and what they were doing with the information. The employees of course were clueless, as this appears to be a standard operating procedure. 

After using an Android scan app, I realized that just about all of the information on the front of the license is embedded in the code.

Are there federal or state laws that prohibit using the information on the barcode for non-government or non-law enforcement purposes?

Thanks!

Brent

1. Serena February 11, 2014 

Brent, I did a quick Google search and came across a state ACLU web site which states that in that particular state there are only limited circumstances when a private business can scan your license. Unfortunately, verifying your identity during a return is one of those circumstances. How unfortunate! So what happens if you don’t have a driver’s license or state ID? Or what happens if you have one but tell the clerk that you don’t? We know it’s OK to not have an ID because the Democrats have declared it discriminatory to require one. (I never imagined something good would come of their ruse, but here it is.)

1. Brent February 11, 2014 

You’re so awesome, Serena! Thank you.

1. Serena February 11, 2014 

I am so bothered by this that I can’t clear my head! So there are laws allowing merchants to scan driver licenses but prohibiting them from selling the info. Who is policing them? Are we relying on internal whistleblowers? This might classify as “appalling”. I have not yet had my license scanned, I’ve only had to show it for visual checks. Thanks so much for the heads up, I’ll figure out how I’m going to handle the situation if it ever occurs. Maybe I’ll try “I don’t have a license” and see what the response is.
6. JJ February 10, 2014 

Yes, laws exist for drivers license information and they apply to companies because it is considered Personally Identifiable Information by the FTC.

Yes, if Target collects it they have to protect it. You know, just like credit cards and contact information. 🙂

And Target is within their rights to refuse your return request if you do not have a receipt and you do not have ID. 

BTW, many retailers subscribe to a service that alerts them to “frequent returners”. If you get tagged that way, you may find their return policy excludes returns by you. Scanning a DL eliminates data entry errors and gives a whole lot more information for the database including something about your likes and dislikes.

It’s just like when a cashier asks for your phone number: tell them it’s unlisted. When they ask for your driver’s license, tell them you don’t carry it with you. See if they’ll accept something else or just press on. (Pro tip: Never tell them you hope to get it back from the judge soon.)

1. Brent February 10, 2014 

Thanks, JJ! It just doesn’t seem right that a retailer should use the information for such a purpose. I think it is justifiable to also question Target’s protection of Personally Identifiable Information. lol.
7. JJ February 11, 2014 

One lesson I learned way too late in life is that “Nobody messes up on purpose.” Once you adopt that philosophy you tend to take a deep breath, pause, and see things in a different light. Yes, I have known a few people who made me seriously question my philosophy. 🙂

The people working at Target aren’t dumb or lazy and in this business all it takes is one tiny crack in your protections and someone will find it and pry you wide open, sometimes in just a few days. That crack can be a seemingly innocuous mistake by a co-worker or even you. This is no longer the realm of the lone hacker but rather worldwide, organized crime and they are much better financed and staffed than any of us could ever be. 

As far as their using that information, well, you voluntarily handed it over upon request in return for something of value to you, that refund. I do disagree with their scanning it without warning but since almost everyone would say “no”, they rely on people not protesting too loudly.

1. Brent February 11, 2014 

Thank you again, JJ. It was indeed my fault for handing over my license. It was a deer in the headlights moment after realizing they were scanning the license, versus manually taking information from it. Well, lesson learned.
8. Rupert February 11, 2014 

Great discussion. I did not see any mention of File Integrity Monitoring. PCI requires FIM to be in place and I was wondering whether this would have alerted that something was going on. Appreciate your thaoughts on this.
9. Mike B. February 11, 2014 

Meanwhile, back at the ranch (in the U.S.), we still carry magnetic strips on our credit cards instead of a digital chip that generates a unique code every time it’s used.
10. JJ February 11, 2014 

FIM will catch the dumb criminals. No good malware nowadays ever touches disk except maybe to store files in a system temp folder and nobody monitors a temp folder. If it never touches the disk, FIM is blind, deaf and dumb.

Mike B., I’m not so sure of that. I’ve got a bud who works in security for a company that produces much of the plastic used around the world, including EMV. He’s said several times that the unique code feature is optional and many, many retailers don’t use it because it slows down transactions even more due to the back-and-forth communications needed. I don’t know enough about the technology to know if that is even possible.

I do know that the mag stripe still exists because most ATMs won’t do EMV, even outside the USA.

1. Rupert February 11, 2014 

Thanks JJ. Given the increased sophistication of malware how do security practitioners defend against ram scraping attacks as it has been alleged to be the case in the Target breach. Is chip and pin implementation the solution? I believe that companies spend a lot of money to secure the perimeter of their network but ignore internal network security such as segmenting their networks i.e. a defense in depth approach. Plus running on old outdated technology make it easy targets for criminals.

1. Paul March 6, 2014 

Rupert asks how to defend from a RAM scraper. The answer is to encrypt at the swipe. Then you have to worry about the recent threat of hackers who substitute their device for yours, but this is easier than defending card numbers.

Here’s the catch. You can’t really get it. We’ve begged every supplier, but you have to have a device, your POS software has to support it, and your processor has to also support it (unless you custom build a system to decrypt and reencrypt for sending to the processor.) Those three elements have to work together.

All the processors talk about it. I haven’t found one that can actually deliver it for a moderately sized merchant. I’ve considered building a single board computer box that sits between the swipe and register computer, but get stymied because I can’t get inside the back end of the POS software.

As far as I am concerned, the problem lies squarely with the processors. They have had end to end encryption for their standalone counter machines for many years, but they still drop the ball at the 

[Showing characters 0 to 19995. Call web_fetch_exa with this URL and offset=19995 to read more.]