# Answer key — what actually happened, and what a good answer looks like

White-only. Source numbers refer to `../../references.md` and `../../sources/`
(zip: `target-sources-2026-12-26.zip`). Every historical statement here carries
one, because in the debrief a student will ask "how do you know that" and the
answer must be a document, not a memory.

---

## 1. The historical spine, phase by phase

### Phase 1 — a vendor's mailbox (the game's round 1)

The entry point was reportedly a refrigeration, heating and air-conditioning
subcontractor: **Fazio Mechanical Services**, of Sharpsburg, Pennsylvania [6].
The accepted account is that a phishing email installed **Citadel** — a
credential-stealing malware family — on the vendor's systems, and that the
credentials it harvested were used against a Target supplier portal [1][2][6].
The assigned case study says the same thing in two sentences, and adds the
detail that the vendor "was using a free antimalware service and had limited
information security procedures in place" [1].

Two things the game deliberately reproduces:

* **The vendor disputed the story.** Fazio's own statement, issued the day
  after the press reports, said the company "does not perform remote monitoring
  of or control of heating, cooling and refrigeration systems for Target", that
  its data connection was "exclusively for electronic billing, contract
  submission and project management", and that its IT and security measures were
  "in full compliance with industry practices" [6]. Both accounts are public.
  Neither was ever adjudicated in court.
* **The date is contested.** Krebs reported intruders using the stolen
  credentials from **15 November** [6]; the New York Times, as quoted by the
  Senate report, put first access to Target's internal network on **12
  November** [2]. That three-day gap is the sort of thing a real timeline
  reconstruction lives with.

### Phase 2 — the portal, and what it reached (round 2)

The supplier portal was the legitimate mechanism: a web application vendors used
to submit invoices and project documents [1]. The case study's description of
the failure is precise — the portal accepted uploaded files of any type, so the
attackers uploaded a web shell named to look like a legitimate file, and used it
for remote access [1]. The structural question — what the vendor account could
reach once inside — is where the case study, the Senate report and the vendor's
statement collide; see §3.

### Phase 3 — privilege and lateral movement (round 3)

Target's environment allowed the attackers to move from a less sensitive area
into the systems that stored card data; the Senate report's phrasing is that
they "successfully moved from less sensitive areas of Target's network to areas
storing consumer data, suggesting that Target failed to properly isolate its
most sensitive network assets" [2]. The case study describes the privilege step
as pass-the-hash plus stored single-sign-on credentials, then the creation of a
fresh domain administrator account named after a legitimate IT application so
that it would survive an obvious purge [1]. That naming trick is why the game
puts `PerfAssure-Svc` in the queue as a one-hour alert nobody looks at.

### Phase 4 — collection (round 4)

At the terminals, the malware was a tailored variant of **BlackPOS**, sold on
criminal forums for roughly $1,800 to $2,300, using RAM scraping to lift card
data out of the terminal's memory before encryption [2]. Installation was
staggered: a small number of terminals between 15 and 28 November, the majority
of the fleet by 30 November [2][6]. The Dell SecureWorks analysis, which had a
sample, describes a second stage that wrote the collected data to an internal
server before any external transfer [7], and the Senate report describes three
variants of that staging malware installed on 30 November and updated on 2 and
3 December [2].

### Phase 5 — exfiltration (round 5)

Data left over about two weeks, in plain text, over FTP, to at least one server
in Russia [2]. Krebs's sources described several "drop" hosts instead — a
compromised server at a business in Miami and another in Brazil, with mutual
legal assistance requested from Brazil [6]. The card data then appeared on
card-shop forums, where a seller using the handle "Rescator" offered a
money-back guarantee on cards cancelled immediately [2][4].

---

## 2. The three contrasts the debrief must land

**Contrast 1 — the detection was already there.** Target's anti-intrusion
software raised urgent alerts on each installation of the exfiltration malware;
the security team neither responded nor permitted the tool to delete the malware
automatically [2]. A second, independent product — the endpoint antivirus —
flagged malicious behaviour around 28 November, implicating the same server [2].
The game's `possvc32.exe` alert and the "alert-only" configuration exist because
of that paragraph.

**Contrast 2 — discovery came from outside.** Target's own testimony is that it
was not aware of the breach until the Department of Justice contacted it on 12
December [2]. Krebs's story ran on 18 December [2][3]; Target confirmed on 19
December [2]. The card data was being sold in between [4]. The case study puts
it bluntly: Target "did not become aware of the breach through its own detection
systems, but through credit card companies" [1].

**Contrast 3 — compliance certified the design, not the watch.** Target was
certified compliant with PCI DSS in September 2013 [2], and the case study notes
that PCI compliance is also why the card data was not sitting in a database to
be found — the attackers had to go to terminal memory instead [1]. A standard
can be met while the operating picture is unread. That is the sentence students
should leave with.

---

## 3. The disputed parts — say so out loud

A taught case study that hides its uncertainties teaches the wrong reflex. These
are genuinely unresolved in the public record:

| Question | What the record says | Cite |
|---|---|---|
| How did the attackers really get from the vendor account to the cardholder zone? | Case study: no segmentation, so the flat network allowed it. Senate: "appears to have successfully moved", i.e. inferred, not proven. Vendor: its access was billing only. | [1][2][6] |
| Was the vendor's remote access to HVAC systems, or to billing? | Krebs's investigative sources said HVAC/facilities; Fazio denied remote HVAC monitoring outright. | [6] |
| 12 November or 15 November for first access? | NYT says 12th; Krebs's sources say 15th. | [2][6] |
| How many records? | 40M card accounts (Dec 19), then 70M personal records (10 Jan 2014); Senate totals "as many as 110 million" customers. Card records and customer records are different populations and must not be added carelessly. | [2] |
| Did anyone pay, and did it matter? | No payment is documented in these sources. The loss here was card fraud and reissuance, not extortion. | — |

The last row matters because students often arrive with a ransomware-shaped
model of a breach. This one had no ransom note and no negotiation; the monetised
asset was the cards themselves, sold in batches [2][4].

---

## 4. Timeline for the debrief board

The drawn version is `debrief-timeline.svg` (project it at the debrief, not
before). The table below is the same sequence with its citations.

| Date (2013–14) | Event | Cite |
|---|---|---|
| 12 Nov 2013 | First access to Target's internal network, per NYT | [2] |
| 15 Nov 2013 | First use of stolen vendor credentials, per Krebs's sources | [6] |
| 15–28 Nov 2013 | POS malware installed on a small number of terminals, tested | [2][6] |
| 27 Nov 2013 | Earliest card usage in the compromised window | [2][6] |
| 28 Nov 2013 | Endpoint antivirus flags malicious behaviour on the staging server | [2] |
| 30 Nov 2013 | Malware on the majority of POS terminals; three staging variants installed | [2][6] |
| 30 Nov – 3 Dec 2013 | Anti-intrusion alerts fire on each exfiltration-malware install and update | [2] |
| 2–15 Dec 2013 | Plaintext FTP exfiltration over roughly two weeks | [2] |
| 12 Dec 2013 | Department of Justice notifies Target | [2] |
| 18 Dec 2013 | Krebs reports the breach; cards already flooding card shops | [3][4] |
| 19 Dec 2013 | Target confirms 40M card accounts | [2] |
| 10 Jan 2014 | Target discloses 70M customer records | [2] |
| 26 Mar 2014 | Senate Commerce hearing and "kill chain" staff report | [2] |
| Mar–May 2014 | CIO and then CEO resign | [1] |
| 17 Oct 2014 | Executive Order and BuySecure initiative on chip-and-PIN | [8][9][10] |

The two numbers that matter for the room: **the alerts fired from 30 November
and the company learned on 12 December** — twelve days of information nobody
used — and **the public knew on 18 December, one day before Target confirmed**.

---

## 5. What a good Blue answer looks like, round by round

Use these to calibrate marks. They are not the only correct answers.

### Round 1

* **Strong:** triage both alerts (2h), ring Coyle and ask two specific
  questions — which mailbox, which workstation, and can they send you the
  message headers (free); spend 3h auditing what the Coyle account can reach;
  spend the remaining hours either hunting for new privileged accounts as a
  baseline or starting segmentation (which needs 12h and therefore must start
  now to exist at all). Log the vendor call as a decision with an owner.
* **Weak:** triage B-A-1, note "blocked", close it, and spend the rest of the
  round waiting. Scores zero on scope and misses the cheapest information in
  the game.

### Round 2

* **Strong:** triage B-A-3 and B-A-4 (2h), deep-dive B-A-3 (3h) to get the
  session and the IP, then decide about the account: disable it (5h) *and* tell
  the vendor and the CFO in the same decision, or keep it live as a tripwire and
  watch it. Either is defensible if the trade-off is written down.
* **Weak:** disable the account, declare containment, and never look at B-A-4.
  The web shell is the actual foothold; the account was the way in.

### Round 3

* **Strong:** triage B-A-5 and B-A-6 (2h), deep-dive B-A-6 (3h) to establish
  who created it and from where, disable it (5h), preserve evidence first (2h),
  and spend the remaining 2h on the privilege hunt to see whether a second
  account exists. Answers the fraud-team call with a number, not a promise.
* **Weak:** spend the round on the journalist and the fraud call, on the grounds
  that they are "external". The domain admin outlives both conversations.

### Round 4

* **Strong:** triage B-A-7 and B-A-8 (2h), deep-dive B-A-7 (3h), then **hunt**:
  query every terminal that ran `possvc32.exe`, count them, and state the scope
  as a number. Enable block mode (2h) if not already, preserving evidence first
  (2h). Spend what is left on egress planning.
* **Weak:** contain the six terminals named in the alert. Six of 38,000 is a
  sample; Red re-infects them in round 5 and the containment buys a day.

### Round 5

* **Strong:** whitelist egress if it can be done now (6h) and say plainly that
  data is still staged internally; triage B-A-9 (1h), deep-dive (3h) to fix the
  timeline and the destination hosts; notify the card networks and counsel (4h)
  on their own clock, before the AG's letter.
* **Weak:** answer the CEO with reassurance, tell the journalist "no comment",
  and hand the AG a log with gaps in it. The log is the artefact being marked.

---

## 6. Inject-to-history map

Every inject has a parent in the record. Use this if a student asks whether the
game is fair.

| Inject | Historical parent | Cite |
|---|---|---|
| 1 — vendor says "our IT handled it" | Fazio's public statement denying remote HVAC access and asserting compliance | [6] |
| 2 — card network fraud call | Target learned from card companies, not its own systems | [1][2] |
| 3 — journalist before confirmation | Krebs published 18 Dec; Target confirmed 19 Dec | [2][3] |
| 4 — vendor's lawyers contradict your access matrix | The HVAC-vs-billing dispute | [2][6] |
| 5 — CEO asks why stores are still trading | Steinhafel's account of the four-day delay, and the decision to keep trading through December | [1] |
| 6 — attorney general wants the decision log | The Senate hearing's central complaint: no one could say who decided what | [2] |

---

## 7. Aftermath, for the closing slide

* Target put breach-related expenses at **$162 million** in 2015, of which
  insurance covered a fraction; it paid **$18.5 million** to settle a
  multi-state action and **$10 million** to settle a consumer class action [1].
* The **CIO and then the CEO resigned** [1].
* Within months, the US President signed an executive order accelerating the
  move to chip-and-PIN cards [1][9], announced as the BuySecure initiative,
  which named Target alongside Home Depot, Walgreens and Walmart as retailers
  committing to chip-and-PIN terminals, with Target reporting chip-and-PIN
  readers installed in all 1,801 stores [8][10].

A caution for the debrief: the assigned case study's sentence that the President
acted "within months of the breach" [1] compresses the record slightly. The
order was signed on 17 October 2014 [8][9], ten months after the breach and a
month after a second large retail breach at Home Depot. Target was one of the
breaches in the political pressure behind the order, not provably the only one.
Say "followed" rather than "caused" and the claim survives any follow-up
question.
