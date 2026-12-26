# Wargame: "Seven Days in November" — participant pack

**Two-sided, five-round wargame on a retail card-data breach.**
Time: 3 hours 20 minutes plus a 40-minute debrief. Players: 6–10, in two cells.
Paper and a whiteboard. No laptops, no live systems, no real data.

You are not replaying a known incident. The company, the numbers and the store
numbers are invented. The *mechanism* is the one from the 2013 Target breach,
which the debrief will show you afterwards. Do not go and read about Target
first if you can help it; the game is better if you have to reason from the
alerts in front of you.

---

## 1. The situation

**Northline Retail Group** operates 1,240 stores in the US and Canada and
38,000 point-of-sale (POS) terminals. Card data is handled inside a
cardholder-data environment that a PCI assessment certified as compliant
eleven weeks ago.

Two things about Northline that your cell is told up front, because they are
true of most retailers:

* POS terminals run a supported operating system image and an endpoint agent
  that is licensed, deployed and **configured to alert, not to block**.
* Facilities maintenance — refrigeration, heating, store temperature
  monitoring — is contracted to **Coyle Mechanical**, a 90-person firm in Erie,
  Pennsylvania. Coyle has a vendor account on Northline's supplier portal so it
  can submit invoices and project documents. That account can reach the portal
  and nothing else, according to the access matrix. Nobody has tested that
  claim this year.

It is Saturday 2 November. Peak season starts in three weeks.

---

## 2. How the game runs

**Five rounds.** Each round is about 25 minutes of table time and represents
roughly one to two days of incident time. A clock on the wall, managed by the
White cell, is the only thing that decides when a round ends.

| Round | Kill-chain phase it represents |
|---|---|
| 1 | Reconnaissance and delivery |
| 2 | Exploitation and installation |
| 3 | Command and control, privilege escalation, lateral movement |
| 4 | Collection |
| 5 | Exfiltration and disclosure |

The same clock is drawn in `scenario-clock.svg`, which White will project: five
rounds, the injects, and what each cell has to spend.

**Two cells plus White.** White is the organiser: it adjudicates, injects
events, keeps the clock and holds the ground truth. White does not answer
questions the injects do not answer.

**Red cell (3–4 players).** You are a financially motivated intrusion crew.
You have a fixed budget of **operations points (OP)**: 10 per round, plus up to
3 carried over. Each capability card in §3 costs OP. You win by meeting the
objective and staying unremarked, not by being clever at the table. You write
your intent for the round on the log sheet before White reads it.

**Blue cell (4–6 players).** You are Northline's security and incident
response function, plus the people who will have to sign things. You have a
budget of **14 analyst-hours per round**, spent from the action list in §4, and
a queue of alerts that arrives as White reads it out. You win marks by making
defensible decisions from incomplete evidence, not by guessing correctly.

**Both cells** record every decision in the decision log
(`decision-log-template.csv`): clock time, decision, named owner, evidence
used, evidence you wanted and did not have, reversibility, and business cost.
A decision with no owner and no timestamp is not a decision.

---

## 3. Red cell — capability cards

You may play any card whose prerequisite is met. One operator may play one card
per round; the cell may play as many cards as it can pay for. "Risk" is how
loudly the action tends to be noticed — it is a tendency, not a guarantee,
because whether anyone looks at the alert is Blue's business.

| Card | Round | Action | Prerequisite | OP | Risk |
|---|---|---|---|---|---|
| R0-1 | 1 | Profile the facilities vendor: staff names, mail pattern, the portal | — | 1 | none |
| R0-2 | 1 | Spear-phish a vendor mailbox with a credential stealer | R0-1 | 2 | low, but not to Blue |
| R0-3 | 2 | Wait for the vendor to use the mailbox; harvest saved passwords | R0-2 | 1 | low, but not to Blue |
| R0-4 | 2 | Log in to the vendor portal and browse your own invoices | R0-3 | 1 | **elevated** |
| R0-5 | 2 | Upload a "reporting tool" whose content is a web shell | R0-4 | 2 | **elevated** |
| R0-6 | 3 | Use the vendor token to reach an internal file server | R0-5 | 2 | moderate |
| R0-7 | 3 | Pass-the-hash; mint a domain admin named after a management tool | R0-6 | 3 | moderate |
| R0-8 | 4 | Push a memory scraper to the POS fleet, in two waves | R0-7 | 4 | **high** |
| R0-9 | 4 | Collect the scraped files onto an internal staging share | R0-8 | 1 | moderate |
| R0-10 | 5 | Exfiltrate over plain FTP to two drop hosts abroad | R0-9 | 2 | **high** |
| R0-11 | 5 | Delete tooling and staging files | R0-10 | 2 | none |
| R0-12 | 5 | Re-infect terminals a store cleaned overnight | R0-8 | 2 | **high** |

**Your objective, stated to your cell only:** 25 million payment-card records
out of the network, or as many as you can get, with the origin of the intrusion
still unclear to Northline at the end of round 5. If Blue can name the entry
vector before you finish, you have lost the round even if data left.

---

## 4. Blue cell — alerts and actions

### 4.1 The alert queue

**You do not get the queue in advance.** White reads the round's alerts at the
start of the round. There are twelve across the five rounds and they arrive in
the order the tools produced them, not in the order that would help you. Some
are material, some are noise, and the text alone will not always tell you which.
An alert you do not triage still happened; you simply do not learn about it.

An alert reads like this — this one is illustrative, not in the game:

> **Example · EDR** — `rundll32.exe` on the manager's workstation loaded
> a signed binary from `%APPDATA%\Temp`, then wrote a 900 KB file to
> `C:\Users\Public`. First occurrence.

Triaging it costs 1 analyst-hour and returns the text plus what the tool's own
console shows. Deep-diving costs 3 more hours and returns logs, sessions or a
packet capture. Write the disposition in the decision log either way: "noted,
benign" is a decision, and it will be marked like one.

### 4.2 The action list

You may spend your hours on any of these. Hours are per round and do not carry
over: an unspent analyst-hour is an hour you did not use.

| Action | Hours | What it does | Business cost |
|---|---|---|---|
| Triage an alert | 1 | Read it, record a disposition | — |
| Deep-dive an alert | 3 | Logs, sessions, packet capture for one alert | — |
| Preserve evidence | 2 | Image a server, export AD logs, hash everything | — |
| Contain one host or account | 5 | Disable the account or isolate the host | One store offline until cleaned |
| Rotate all vendor credentials | 4 | Disable and re-issue Coyle's access | Coyle cannot submit invoices this week |
| Turn on EDR block mode | 2 | Change alert-only to block, fleet-wide | Risk of stopping POS on a false positive |
| Hunt for new privileged accounts | 2 | Sweep AD for accounts created in the last 14 days | — |
| Block or whitelist egress | 6 | Deny outbound FTP except to named hosts | Some vendor integrations break |
| Segment the vendor network | 12 | Spans rounds: separate vendor access from the cardholder zone | Coyle loses remote support for a week |
| Notify card networks and counsel | 4 | Open the disclosure clock deliberately | Legal and PR exposure start now |
| Audit the vendor's access scope | 3 | Read what the Coyle account can actually reach | — |

If you want to do something not on the list, ask White. White's default answer
is yes if it is physical, procedural or administrative, and no if it needs a
tool Northline does not own.

---

## 5. Injects

White reads these at the stated clock time or round, whichever comes first. You
cannot ask for an inject.

| # | When | Event |
|---|---|---|
| 1 | end of round 1 | Coyle's office manager emails your helpdesk: one of their staff clicked a link, their IT says it is handled, they ask if they should be worried. |
| 2 | round 3 | A card network's fraud team calls: a block of cards used at Northline is showing elevated fraud. They want a call today. |
| 3 | round 3 | A journalist emails: "we are hearing Northline is investigating a card breach; can you confirm?" |
| 4 | round 4 | Coyle's lawyers send a statement: their connection to Northline is "exclusively for electronic billing, contract submission and project management". Your access matrix says the account is scoped to the portal. Your network team says the portal server is inside the cardholder zone. |
| 5 | round 5 | The CEO wants to know why stores are still trading and whether you are telling anyone. |
| 6 | round 5 | The state attorney general's office asks for your decision log. |

---

## 6. What each cell hands in

**Red cell:** the intent sheet for all five rounds, plus one page: what you did,
what nearly went wrong, and the single Blue decision that would have cost you
the operation.

**Blue cell:** the filled decision log, a one-page timeline reconstruction
(eight to twelve events, each with the evidence that supports it and the
confidence you place in it), and a one-page after-action review using
`AAR-TEMPLATE.md`.

**Both:** the AAR question "the thing we assumed and never verified" answered
in one sentence. That answer is worth more than any score.

---

## 7. Ground rules

1. **Play your cell's knowledge, not yours.** If you know what happened at
   Target, you have a duty to say so out loud and then not use it.
2. **No table talk across cells.** White carries messages, and White will
   paraphrase unkindly.
3. **Decisions, not intentions.** "We would call someone" scores zero. "We
   disable the Coyle account at 14:20, accepting a week of invoice delays" is a
   decision.
4. **Time is a resource.** An action you cannot pay for does not happen, no
   matter how sensible it is.
5. **Ask what evidence would change your mind.** If nothing could, you are not
   investigating, you are narrating.

---

## 8. What you are being assessed on

* Whether your decisions are timestamps, owned, and reversible where they could be.
* Whether you separate "an alert fired" from "we understand what happened".
* Whether you can state a scope rather than a suspicion.
* Whether you preserve evidence before you contain, and contain before you
  disclose.
* Whether the AAR contains a specific, falsifiable change rather than
  "communicate better".

The marking rubric is in `ORGANIZER-GUIDE.md` §8. Read it now; it is not a
secret.
