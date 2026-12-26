# Target, 2013: the twelve days nobody read the alerts

**Course case study — 4th year undergraduate security module**
Module fit: incident response, detection engineering, third-party risk, security economics
Lab time: 3h20 wargame + 40 min debrief (or 90 min short version)
Last research pass: 26 December 2026 · sources archived in [`sources/`](sources/) ([zip](sources/target-sources-2026-12-26.zip))

---

## 1. At a glance

| | |
|---|---|
| Incident | Theft of payment-card data from point-of-sale terminals in US Target stores |
| Window | Card data taken from terminals between 27 November and 15 December 2013 [2][6] |
| Entry | Credentials stolen from a third-party refrigeration/HVAC subcontractor [1][6] |
| Mechanism | Supplier portal → web shell → privilege escalation → RAM-scraping malware on POS terminals → internal staging → plaintext FTP out [1][2][7] |
| Discovery | Not by Target's own monitoring: the Department of Justice notified Target on 12 December 2013 [2] |
| Disclosure | Krebs reported 18 December [3]; Target confirmed 19 December [2] |
| Scale | 40M card accounts [2]; a further 70M customer records disclosed 10 January 2014 [2]; the Senate totals "as many as 110 million" customers [2] |
| Compliance | PCI DSS certified September 2013 [2] |
| Alerts ignored | Anti-intrusion software raised urgent alerts on each exfiltration-malware install from 30 November; endpoint AV flagged the staging server around 28 November [2] |
| Aftermath | $162M in expenses, $18.5M multi-state settlement, $10M class settlement, CIO and CEO resigned [1] |

The one sentence to remember: **the compromise was detected repeatedly, by
machines, and nothing happened** — the twelve days between the first urgent
alert and the call from Justice are the case.

---

## 2. Why this case is worth teaching

1. **It separates detection from response with a stopwatch.** Almost every
   other teaching case is about a missing control. This one has the control,
   deployed and firing, and the failure is organisational: an alert-only
   configuration nobody owned, and a queue nobody emptied [2].
2. **The assigned case study and the Senate record disagree by omission.** The
   Columbia SIPA case [1] tells the story as segmentation plus a careless
   vendor and never mentions the ignored alerts. The Senate staff report on the
   same breach is built around them [2]. Reading the two side by side is the
   exercise in source criticism that most students never get in a security
   course.
3. **The vendor's account contradicts the victim's.** The intrusion is
   attributed to a facilities contractor's stolen credentials [6]; the
   contractor's own statement the next day denied remote monitoring of HVAC
   systems and said its access was for billing only [6]. Two public accounts,
   both plausible, neither adjudicated. Students have to write an incident
   report that survives both.
4. **Compliance is exposed as a design review, not a watch.** Target was certified
   against PCI DSS in September 2013, weeks before the breach [2], and compliance is also why
   the attackers had to scrape terminal memory instead of reading a database
   [1]. Both facts belong in the same paragraph, and students resist that.
5. **It is a policy case as well as a technical one.** A US President signed an
   executive order on payment-card security within a year [1][9], naming Target
   among retailers committing to chip-and-PIN terminals [8][10]. The line
   between an incident and a market intervention is worth arguing about.
6. **The malware was invisible to the tools of the day.** A source close to the
   investigation said none of the 40-plus commercial engines on VirusTotal
   flagged the POS malware or the related tooling at the time it was installed
   [5]. "Our AV would have caught it" is the first thing a class says, and this
   is the fact that answers it.

---

## 3. Background

**The retailer.** Target operated nearly 2,000 stores in the US and Canada and
was the third-largest US retailer in 2013 [1]. Card data is captured at the
point of sale: the terminal reads the magnetic stripe, and for a fraction of a
second the track data sits in the terminal's memory before it is encrypted and
sent to the payment processor [2][5]. That window is the whole attack surface.

**The payment stack.** US cards in 2013 were magnetic-stripe only; chip-and-PIN
was not yet deployed at scale [8][10]. Track data is enough to clone a card,
which is why stolen card records are sold in batches on card-shop forums with
success-rate statistics [4].

**The supplier.** Facilities maintenance — refrigeration, heating, store
temperature monitoring — was contracted out. The contractor used a Target
supplier portal for invoices and project documents [1][6]. Nothing about that
arrangement is unusual; the same pattern exists in most large retailers, which
is why the case generalises.

**The environment.** Flat enough that a vendor credential could be used to reach
systems no vendor had business on [1][2], and monitored by tools — a
network/host anti-intrusion product and a separate endpoint antivirus — whose
findings were not acted on [2].

---

## 4. How the breach worked

Laid out as the phases used in the wargame. The phase names follow the
intrusion kill chain, which is also how the Senate staff report analysed it
[2].

### 4.1 Access through a vendor (reconnaissance and delivery)

A phishing email delivered credential-stealing malware — Citadel — to the
contractor's systems [1][2][6]. The contractor's own description of its
posture was a free antivirus product and limited security procedures [1]. The
harvested credentials worked on the supplier portal.

### 4.2 The portal as the foothold (exploitation)

The portal accepted uploaded files and did not restrict their type, so the
attackers uploaded a web shell given the name of a legitimate file and used it
for remote access [1]. This is the step that turns a billing relationship into
an interactive session inside the network.

### 4.3 Privilege and lateral movement

Stored single-sign-on credentials and pass-the-hash gave administrator rights;
the attackers then created their own domain administrator account, named after a
legitimate IT application so that a routine account review would slide past it
[1]. The Senate report's assessment is carefully hedged — the attackers
"appear to have successfully moved from less sensitive areas" to the systems
holding consumer data, "suggesting" inadequate isolation [2].

### 4.4 Collection at the terminal

Where the card data lived, the malware was a memory scraper. Symantec called the
family **Reedum**, with a service named `POSWDS`; a sample was uploaded to a
multi-engine scanning service on 18 December and drew no detections from the
40-plus engines then in use, and the same family had appeared in earlier
intrusions from June 2013 [5]. Reports describe the Target variant as a
tailored BlackPOS build sold on criminal forums for about $1,800–$2,300 [2].
Installation was staged: a handful of terminals between 15 and 28 November used
to prove the tool worked, the majority of the fleet by 30 November [2][6].

### 4.5 Staging and exfiltration

Collected files were written to an internal server first — Dell SecureWorks'
analysis of a sample shows the memory scraper's output being moved over a file
share to an intermediate host inside Target's network [7] — with three variants
of the staging malware installed on 30 November and updated on 2 and 3 December
[2]. From there the data left in plain text over FTP, over roughly two weeks,
to at least one server in Russia [2]; Krebs's sources described several
"drop" hosts, including compromised machines at a business in Miami and in
Brazil [6].

### 4.6 What the defenders' tools saw

This is the part the assigned case study omits and the reason this study exists:

* The anti-intrusion product raised urgent alerts on **each** installation of
  the exfiltration malware. The security team neither responded to the alarms
  nor allowed the product to delete the malware automatically [2].
* The endpoint antivirus separately detected malicious behaviour on or about 28
  November, implicating the same server that the other product had flagged [2].
* Nobody joined the two findings, and no one emptied the queue. Target's own
  testimony is that the company learned of the breach from the Department of
  Justice on 12 December [2].

---

## 5. Timeline

Full machine-readable version with claim/confirmed status in
[`timeline.csv`](timeline.csv), and a drawn version in
[`lab/wargame/debrief-timeline.svg`](lab/wargame/debrief-timeline.svg).

| Date | Event |
|---|---|
| 12 Nov 2013 | First access to Target's internal network, per the New York Times as quoted by the Senate report [2] |
| 15 Nov 2013 | First use of the stolen vendor credentials, per Krebs's sources [6] |
| 15–28 Nov 2013 | POS malware installed on a small number of terminals and tested [2][6] |
| 27 Nov 2013 | Earliest card usage in the compromised window [2][6] |
| 28 Nov 2013 | Endpoint antivirus flags malicious behaviour on the staging server [2] |
| 30 Nov 2013 | Majority of POS terminals infected; three staging-malware variants installed [2][6] |
| 30 Nov–3 Dec 2013 | Urgent anti-intrusion alerts fire on each exfiltration-malware install and update [2] |
| 2–15 Dec 2013 | Plaintext FTP exfiltration, roughly two weeks [2] |
| 12 Dec 2013 | Department of Justice notifies Target [2] |
| 18 Dec 2013 | Krebs publishes; card data already flooding card shops [3][4] |
| 19 Dec 2013 | Target confirms 40M card accounts [2] |
| 10 Jan 2014 | Target discloses 70M customer records [2] |
| 26 Mar 2014 | Senate Commerce hearing and staff "kill chain" report [2] |
| Mar–May 2014 | CIO, then CEO, resign [1] |
| 17 Oct 2014 | Executive Order and BuySecure initiative on chip-and-PIN [8][9][10] |

---

## 6. Impact and aftermath

**Direct.** 40 million card accounts exposed between 27 November and 15 December
2013 [2], then 70 million records of names, addresses, phone numbers and email
addresses disclosed on 10 January 2014 [2]. Encrypted debit-card PINs were among
the data taken, contradicting Target's initial denial [2]. The Senate report
totals "as many as 110 million" customers affected [2] — note that card records
and customer records are different populations and should not be added casually.

**Financial.** $162 million in breach-related expenses by 2015, of which
insurance covered only a fraction; an $18.5 million multi-state settlement; a
$10 million consumer class settlement [1].

**Human.** The Chief Information Officer and then the Chief Executive resigned
[1]. The CEO's defence of the four-day gap between detection and disclosure —
that day one was spent making the environment safe and the company was
confident customers could shop without risk — became the case study's lesson in
crisis communication [1].

**Market and policy.** Within a year the US administration launched the
BuySecure initiative and signed an executive order directing federal cards and
terminals to chip-and-PIN, with Target among the retailers named as committing
to chip-and-PIN terminals [8][9][10]. The assigned case study describes the
order as following "within months of the breach" [1]; the order was signed on 17
October 2014, ten months later and a month after a second large retail breach.
Target was one of the breaches in the political pressure, not provably the sole
cause — a distinction worth making in class.

---

## 7. Detection — what would have fired, and what to do about it

The case has no exploit to detect. What it has is a queue. The five signals
below are the ones the real environment produced, in the order they mattered.

| Signal | What it sees | What it misses | Why it was not enough |
|---|---|---|---|
| New account added to a privileged group minutes after a new service account is created | Persistence by the intruder | Nothing, if the account is named plausibly | It fired; nobody looked [2] |
| Vendor/service account authenticating to a host it has never touched | Lateral movement from the vendor path | Legitimate vendor work to that host | No baseline existed to compare against |
| Endpoint process writing a multi-megabyte file then opening a network connection | Collection and staging | Slow, low-volume collection | Agent in alert-only mode [2] |
| Bulk write to an internal share outside backup window | Staging | Encrypted or compressed staging | Same |
| First-seen outbound FTP to a new external host | Exfiltration | Exfil over allowed protocols | No egress whitelist [2] |

The uncomfortable lesson: **three of these five were visible in the real
incident and two of them produced alerts**. The gap was not telemetry. It was
authority — who may block, who must read, and who is accountable for an empty
queue. Exercise 5 in §10 asks students to build the two most valuable rules; the
detection content is deliberately not shipped pre-written, because a rule
written by a student who has to justify the threshold is worth more than one
copied from a repository.

---

## 8. Mitigation, ordered by what actually works

1. **Give the blocking decision an owner.** A detection product that may not act
   is a logging system with a licence fee. Name the person who can turn block
   mode on, and the risk they accept by doing it [2].
2. **Segment vendor access from the cardholder environment.** The vendor needed
   a portal, not a network [1][2].
3. **Make privileged-account creation loud and reviewed.** The attacker's
   persistence depended on one plausible-looking service account [1].
4. **Whitelist egress.** Two weeks of plaintext FTP to first-seen hosts [2]
   survives on no network that has an outbound policy.
5. **Test the access matrix you wrote down.** The dispute over what the vendor
   account could reach [6] is a documentation failure before it is a technical
   one.
6. **Rehearse the first 24 hours.** The four-day gap [1] and the twelve-day gap
   [2] are both process failures with named owners missing.
7. **Treat PCI DSS as a floor.** Certified in September, breached in
   November [2].

---

## 9. The lab

A two-sided wargame, "Seven Days in November": a fictional retailer with Target's
mechanisms, a Red cell playing the intrusion, a Blue cell playing the security
function with 14 analyst-hours a round, and a White cell adjudicating from the
historical record. Paper only.

Start at [`lab/wargame/README.md`](lab/wargame/README.md). The facilitator needs
[`lab/wargame/ORGANIZER-GUIDE.md`](lab/wargame/ORGANIZER-GUIDE.md) and
[`lab/wargame/ORGANIZER-ANSWER-KEY.md`](lab/wargame/ORGANIZER-ANSWER-KEY.md);
participants get [`lab/wargame/PARTICIPANT-PACK.md`](lab/wargame/PARTICIPANT-PACK.md)
only.

**Safety:** nothing in this lab touches a system. The "red cell" is a set of
index cards. There is no exploit code, and none is needed — the incident was an
abuse of legitimate access.

---

## 10. Exercises

Each exercise names the artefact handed in and what it demonstrates. Weights sum
to 100.

1. **Play the game, then write the AAR (30%).** Hand in the filled decision log
   and the one-page `AAR-TEMPLATE.md`. Demonstrates that you can separate an
   alert from an attribution and price a containment decision.
2. **Reconstruct the timeline (15%).** Twelve events from the sources, each with
   a citation and a confidence label; where two sources disagree (12 vs 15
   November; HVAC access vs billing only), say so rather than picking one
   silently. Demonstrates source criticism.
3. **Write the incident report the vendor and the victim could both sign
   (15%).** Two pages, no adjectives, every claim either evidenced or marked
   "not established". Demonstrates that you can hold a contested record.
4. **Answer the journalist (10%).** A 200-word statement given the facts you
   actually hold at round 3 of the game. Marks for what you decline to say.
5. **Build two detection rules (20%).** Write (a) a rule for a new privileged
   account created within 15 minutes of a new service account, and (b) a rule for
   a POS-terminal process writing more than 2 MB outside a maintenance window.
   Each needs a false-positive estimate and a named review owner. Then **break
   your own rule**: describe the cheapest change an attacker could make that
   keeps them inside your threshold. Demonstrates that a rule is a policy with
   numbers attached.
6. **One page on the compliance question (10%).** Given that Target was certified
   against PCI DSS in September 2013, argue for or against the proposition
   that compliance frameworks measure the wrong thing. Cite at least four
   sources.

---

## 11. Discussion prompts

Four questions with no answer in this document, chosen because a class will
split on them:

1. The machines detected the breach and the humans did not act. Is that an
   engineering failure, a management failure, or a decision-rights failure — and
   which of the three would you fix first with a fixed budget?
2. If the vendor's account of its own access was true, the intrusion required a
   second, unknown step inside Target's network. Which account of the breach
   would you put in the report, and what would you do about the uncertainty?
3. Target kept its stores trading through the disclosure. Was that the right
   call given the card data was already gone by 15 December?
4. An executive order on payment cards followed within a year. Should a breach
   of this kind produce regulation, or does regulation simply arrive on the
   calendar of the loudest incident?

---

## 12. References

Numbered as used inline. Long-form annotations and reliability notes are in
[`references.md`](references.md); the archived text of each is in
[`sources/`](sources/).

1. Steinberg, S., Stepan, A. and Neary, K. *Target Cyber Attack: A Columbia
   University Case Study* (SIPA-21-0021.1). Columbia SIPA Case Consortium for
   the Picker Center Digital Education Group, 2021. — the assigned case; strong
   on narrative, silent on the ignored alerts.
2. U.S. Senate Committee on Commerce, Science, and Transportation. *Protecting
   Personal Consumer Information from Cyber Attacks and Data Breaches*, S. Hrg.
   113-531 (26 March 2014), containing the Majority Staff report "A 'Kill
   Chain' Analysis of the 2013 Target Data Breach". — the primary document for
   this study; the alert record is here.
3. Krebs, B. "Sources: Target Investigating Data Breach." Krebs on Security, 18
   December 2013. — the story that broke it.
4. Krebs, B. "Cards Stolen in Target Breach Flood Underground Markets." Krebs on
   Security, 20 December 2013. — how the monetisation worked.
5. Krebs, B. "A First Look at the Target Intrusion, Malware." Krebs on Security,
   15 January 2014. — the POS malware family, and the zero-detection detail.
6. Krebs, B. "Target Hackers Broke in Via HVAC Company." Krebs on Security, 5
   February 2014. — the vendor, the dates, the drop hosts, and the vendor's
   rebuttal statement.
7. Jarvis, K. and Milletary, J. *Inside a Targeted Point-of-Sale Data Breach.*
   Dell SecureWorks Counter Threat Unit, 24 January 2014. — the staging path,
   from a sample (partial capture; see `sources/NOTICE.md`).
8. The White House. "FACT SHEET: Safeguarding Consumers' Financial Security."
   17 October 2014. — BuySecure, and the retailers that signed on.
9. The White House. "Executive Order — Improving the Security of Consumer
   Financial Transactions." 17 October 2014. — the order itself.
10. The White House. "Remarks by the President on Protecting American
    Consumers." 17 October 2014. — the political framing, in his words.

---

## Method note and caveats

* **The date of first access is contested.** Krebs's sources say 15 November [6];
  the New York Times, quoted in the Senate report, says 12 November [2]. The
  timeline marks the 12th as "reported" and the 15th as "reported", not
  "confirmed".
* **The vendor's role is contested.** The HVAC/refrigeration attribution comes
  from investigative reporting [6]. The vendor's own statement denied remote
  HVAC monitoring and described billing-only access [6]. This study reports both
  and adopts neither.
* **The Senate report's own hedges are preserved.** Its language about lateral
  movement is "appears to have" and "suggesting"; it was written before Target's
  forensic report was public. Quoting it as settled fact would be an
  overstatement, and the study does not.
* **The "110 million" figure** is the Senate's total of affected customers [2];
  the two disclosed populations (40M card accounts, 70M customer records) are
  not the same set and are not summed here.
* **The assigned case study [1] is a secondary source** written for a policy
  audience. It is used for the narrative, the executive quotations and the cost
  figures, and wherever it can be checked against [2] it has been.
* **The political causal claim is softened deliberately.** The SIPA case says
  the President acted "within months of the breach" [1]. The executive order was
  signed on 17 October 2014 [8][9], ten months later, after a second major
  retail breach. This study says the order *followed* the breach and named
  Target among the participants [8][10], rather than asserting that Target
  caused it.

---

*Educational use only. Nothing in this case study is an instruction to test,
attack or defend any live system. The wargame is played on paper.*
