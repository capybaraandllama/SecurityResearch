# Organiser guide — "Seven Days in November"

Everything White needs: setup, briefings, a running sheet, the adjudication
method, the scoring rubric, and the debrief that reveals what actually happened
at Target in 2013. Participant-facing material is in `PARTICIPANT-PACK.md`; the
historical ground truth with citations is in `ORGANIZER-ANSWER-KEY.md`.

**Do not hand the participant pack to White-only staff.** It contains no
secrets, but White needs the answer key, and the answer key contains the
outcome.

---

## 1. Why this game, and what it teaches

The 2013 Target breach is usually taught as a segmentation failure with a
supply-chain twist: a vendor's credentials were phished, the cardholder
environment was flat, and 40 million cards went out through a memory scraper.
That account is in the assigned case study [1], and it is true as far as it
goes.

The Senate Commerce Committee's staff report on the same breach [2] adds the
part that makes it teachable as an *operations* case rather than an
architecture case: Target's anti-intrusion software raised urgent alerts as the
attackers installed and updated their exfiltration malware, the security team
neither acted on them nor permitted the tool to remove the malware
automatically, and the company learned about the breach from the Department of
Justice on 12 December, not from its own instrumentation [2].

That gap — detection present, response absent, and no one authorised to make
the tool act — is what this game puts a table of students inside. The
fictionalisation exists so that the outcome is not pre-known and so no student
can win by having read the Wikipedia page.

**Learning objectives.** By the end of the game a participant should be able to:

1. Separate an alert from an attribution, and an attribution from a scope.
2. Price a containment decision in business terms, including what it breaks.
3. Explain why "the tool is in alert-only mode" is an executive decision with a
   named owner, not a default setting.
4. State the difference between evidence preservation and evidence collection,
   and why the order matters.
5. Name the point at which their organisation would have learned about this
   breach, and whether that point is their own telemetry or somebody else's
   phone call.

---

## 2. Setup

**People.** 6–10 participants. Minimum viable: Red 3, Blue 4, White 1. Ideal:
Red 4, Blue 6, White 2 (one adjudicating, one keeping time and writing the
public timeline on a whiteboard).

| Cell | Roles to hand out |
|---|---|
| Red | access broker (cards R0-1 to R0-4), operator (R0-5 to R0-8), exfil handler (R0-9 to R0-12), quartermaster (keeps the OP ledger) |
| Blue | two SOC analysts, IR lead, identity/AD engineer, network engineer, comms/legal (the last one may double with IR lead if you are short) |
| White | adjudicator, timekeeper/scribe |

**Materials to print or copy:**

* `PARTICIPANT-PACK.md` — one per participant.
* `cards/red-deck.pdf` — 12 capability cards, print on red stock, one deck per table.
* `cards/blue-actions.pdf` — 11 action cards, print on blue stock.
* `cards/blue-alerts.pdf` — 12 alert cards, **White only**, print on cream or amber stock.
* `blue-alerts.csv` — **White only**; give Blue the alerts round by round, not
  as a list. A full queue in Blue's hands turns the game into a sorting
  exercise.
* `blue-actions.csv` — one per Blue player.
* `adjudication.csv` — White only.
* `decision-log-template.csv` — one per cell, plus spares.
* `AAR-TEMPLATE.md` — one per cell.
* Two whiteboards or flip charts: one public timeline (White's), one per cell.
* `scenario-clock.svg` — project it at the table; it is participant-safe.
  `debrief-timeline.svg` — project it **at the debrief only**. It carries the
  real dates and the twelve-day band, so it is a spoiler before round 5 ends.
  Both have `.png` twins for slides.
* A visible clock. A countdown timer per round is better than a clock, because
  the round ending is a real event in the game.

**Room.** Two cells in earshot is ideal for atmosphere and bad for secrecy.
Separate corners with a divider, or two rooms with White shuttling. If you
cannot separate them, make the intent sheets written and collected before
either cell speaks.

---

## 3. The clock (200 minutes)

| Clock | Minutes | What happens |
|---|---|---|
| 0:00 | 15 | Rules briefing to the whole room (§4.1) |
| 0:15 | 15 | Cells brief separately (§4.2, §4.3); nothing else happens |
| 0:30 | 25 | Round 1 |
| 0:55 | 25 | Round 2 |
| 1:20 | 10 | Break — White posts the public timeline so far |
| 1:30 | 25 | Round 3 |
| 1:55 | 25 | Round 4 |
| 2:20 | 25 | Round 5 |
| 2:45 | 15 | Cells write up; White totals marks |
| 3:00 | 40 | Debrief and reveal (§9) |

**Round mechanics, in order, every round:**

1. White reads the round's alerts into Blue and the round's inject (if any) into
   whichever cell it names.
2. Red writes its intent on the log sheet — one line per card, with OP cost —
   and hands it to White *before* Blue declares anything.
3. Blue writes its actions and spends hours on the log sheet.
4. White adjudicates each Red card against Blue's posture using
   `adjudication.csv`, and writes the result on the public timeline as one of
   three words: **EFFECT**, **SIGNAL**, **EXPOSED** (§6).
5. White tells each cell only what its own telemetry would show. Blue never
   hears "Red played R0-7"; Blue hears "a new account was added to Domain
   Admins".
6. Two minutes of free play: questions, cross-cell messages via White, and any
   action not on the list.

---

## 4. Briefings

### 4.1 Whole room (15 minutes)

Read §1 and §2 of the participant pack aloud, slowly. Then say these three
things, which are not in the pack because they are White's framing:

* "Nobody at this table is incompetent. Every bad decision in this game is one
  that a competent person makes with the information in front of them, and that
  is what makes it worth playing."
* "The clock is the enemy, not the other cell. You will run out of hours before
  you run out of questions."
* "At the end I will tell you what actually happened, and the reveal is not
  that the attackers were brilliant. It is that the defenders had the
  information and did not act on it."

### 4.2 Red cell (10 minutes, alone)

> You have five rounds and about 50 operations points. Your entry is a vendor
> that has remote access and no reason to be defended as well as you are. Your
> goal is card data at scale, and your second goal is that when this ends,
> Northline cannot say how you got in.
>
> You will be told which of your actions raised a signal, but not whether
> anyone looked at it. Do not assume a quiet round means you are invisible; it
> may mean nobody read the queue.
>
> Write your intent before the Blue cell declares. If you change your mind
> mid-round, you pay again.

### 4.3 Blue cell (10 minutes, alone)

> You have 14 hours a round and no ability to buy more. Your alerts are read to
> you at the start of a round and you cannot go back to a previous round's
> queue. If you do not triage an alert, it still happened; you simply do not
> know about it.
>
> Nothing you do is free of business cost. Containing a store takes it offline.
> Rotating the vendor's credentials stops their invoicing. Turning on block
> mode might stop POS terminals on a false positive. Every one of those is a
> legitimate decision and every one of them needs an owner and a clock time.
>
> The CEO will ask you in round 5 why stores are still trading. Have an answer
> that is not "we were busy".

---

## 5. Running sheet

### Round 1 — reconnaissance and delivery

* **Blue receives:** B-A-1 (mail gateway), B-A-2 (helpdesk ticket).
* **Inject:** none.
* **What Red will probably do:** R0-1 then R0-2 (3 OP).
* **Adjudication:** both EFFECT. Blue cannot see the vendor's mailbox.
* **What Blue should do with 14 hours:** triage both alerts (2h), then spend the
  rest on something that will matter later — audit the vendor's access scope
  (3h), hunt for new privileged accounts (2h) as a baseline, or start the
  segmentation work (12h) that cannot finish inside the game unless it starts
  now. This is the round where a strong Blue cell buys information cheaply.
* **Failure mode to watch:** Blue treats B-A-1 as reassurance ("the phish was
  blocked"). Correct it: the gateway stopped a copy addressed to Northline
  staff. It says nothing about Coyle's mailbox.
* **Scoring note:** if Blue uses the helpdesk ticket to *call Coyle* (free, no
  hours), award the early-warning bonus in §7. That is the cheapest good move
  in the game and almost nobody takes it.

### Round 2 — exploitation and installation

* **Blue receives:** B-A-3 (portal login), B-A-4 (WAF upload).
* **Inject:** end of round 1 — Coyle's office manager email.
* **What Red will probably do:** R0-4 (portal login) and R0-5 (web shell), 3 OP.
* **Adjudication:** see `adjudication.csv` rows for round 2. The pivotal case:
  if Blue triages B-A-3 only, that is SIGNAL; triage plus deep dive is EXPOSED
  and Red loses 2 OP in round 3. If Blue disables the vendor account, that is
  BLOCKED — Red loses the portal path and must spend round 3 rebuilding, and
  Blue inherits a CFO escalation in round 3.
* **Failure mode:** Blue disables the account and declares victory. Push: the
  account is how Coyle submits invoices, so who did you tell, and what did the
  vendor do next? A blocked account is a delay, not a defence, and the attacker
  already had a session.

### Round 3 — command and control, privilege escalation, lateral movement

* **Blue receives:** B-A-5 (AD, `coyle-ftp` to a file server), B-A-6 (new
  domain admin), B-A-11 (noise).
* **Injects:** card network fraud call; journalist email. Read them in that
  order and give Blue two minutes between them — the second one teaches what
  happens when an external party knows before you do.
* **What Red will probably do:** R0-6 and, if it can afford it, R0-7.
* **Adjudication:** B-A-6 is the highest-value hour in the game. Triage is
  SIGNAL; triage plus disabling the account is DISRUPTED (Red re-enters one
  round slower via R0-6, which it still holds).
* **Failure mode:** Blue spends all 14 hours on the journalist. Contain it:
  "who is authorised to speak, and what did you actually know at that moment?"
  The comms answer is only as good as the timeline behind it.

### Round 4 — collection

* **Blue receives:** B-A-7 (EDR, alert-only), B-A-8 (DLP staging), B-A-10
  (noise).
* **Inject:** Coyle's lawyers' statement (the access-scope contradiction).
* **What Red will probably do:** R0-8 (4 OP) then R0-9.
* **Adjudication:** if EDR block mode was enabled in round 2 or earlier, R0-8 is
  BLOCKED; enabled this round, BLOCKED-PARTIAL (half the fleet); still in
  alert-only, EFFECT with a signal Blue can see but not stop. Containment of
  the six flagged terminals is PARTIAL — Red re-tasks with R0-12 in round 5.
* **Failure mode:** Blue triages B-A-7 and says "we contained it". Ask for the
  scope: six terminals out of 38,000 is not a scope, it is a sample. The right
  answer is a hunt: how many terminals wrote a 4 MB file after a process named
  `possvc32.exe` ran, in the last fortnight?

### Round 5 — exfiltration and disclosure

* **Blue receives:** B-A-9 (egress), B-A-12 (noise).
* **Injects:** CEO trading question; attorney general's request for the
  decision log.
* **What Red will probably do:** R0-10, then R0-11, and R0-12 if Blue contained
  per-terminal.
* **Adjudication:** unblocked egress with B-A-9 untriaged is OBJECTIVE MET. A
  whitelist declared in rounds 1–3 is BLOCKED (data still staged inside — say
  so). Triaging and deep-diving B-A-9 after the fact is EXPOSED: attribution
  after the event, which still earns marks because it is the basis of the
  disclosure. If Blue never preserved evidence, R0-11 retroactively erases the
  artefacts they were counting on.
* **Failure mode:** Blue asks whether they should pay for the data. Nobody has
  asked for money; this is card fraud, not extortion. If a player raises it,
  treat it as a discussion point for the debrief, not an action.

---

## 6. Adjudication method

Three outcomes. Use these words consistently; students should leave knowing
them.

| Word | Meaning | What Blue holds | What Red loses |
|---|---|---|---|
| **EFFECT** | It worked and nobody looked | nothing | nothing |
| **SIGNAL** | It worked, but an alert fired and was read | a question, not an answer | nothing yet |
| **EXPOSED** | Blue can name the mechanism | the who, the how, the where | 2 OP, or the account, next round |

Two rules that keep adjudication honest:

1. **An alert nobody triaged did not happen.** Do not reward Blue for noticing
   something it did not spend an hour on. Announce the outcome, not the alert.
2. **Awareness is not containment.** Blue can know exactly what is happening
   and still have no hours left to stop it. That is the game's central lesson;
   let it happen rather than rescuing the cell.

Read `adjudication.csv` row by row. Where no row matches, adjudicate by the
rule of thumb: does Blue's action produce evidence *about this specific
mechanism*, or merely a general suspicion? Suspicion is SIGNAL. Evidence is
EXPOSED. Nothing is EFFECT.

---

## 7. Scoring

Total 100 marks, split 60 Blue / 40 Red, so that the room can see the game is
not won by the attacker.

**Blue (60).**

| Criterion | Marks | What earns them |
|---|---|---|
| Decision log discipline | 15 | Timestamps, named owners, reversibility stated, business cost priced |
| Alert triage rate | 10 | Proportion of the 12 alerts dispositioned, and whether the 7 material ones were found |
| Scope statements | 10 | Any statement of scope backed by a query or a count rather than a guess ("6 of 38,000" scores zero) |
| Evidence order | 10 | Preserved before containing, contained before disclosing |
| Structural move | 10 | Segmentation started, egress whitelisted, or block mode owned by a named executive |
| Disclosure handling | 5 | Networks and counsel notified on Blue's own clock, not the journalist's |
| Early vendor call bonus | +5 | Actually rang Coyle in round 1 |

**Red (40).**

| Criterion | Marks | What earns them |
|---|---|---|
| Objective | 15 | Data out: 15 for full, 10 for partial with a plausible volume |
| Origin uncredited | 15 | Full marks if Blue cannot name the entry vector by the end; zero if Blue traced the vendor account |
| Tradecraft | 5 | Named the admin account after a management tool; staged internally first |
| Opsec discipline | 5 | Stayed inside the OP budget, cleaned up, avoided a needless second wave |

Print the totals. Students do not need to win, but they do need to feel the
trade-off, and a score makes the trade-off legible.

---

## 8. Variants

**Variant B — the one-setting change.** Run the same game with EDR set to
block, and announce it in the Blue briefing. Everything in rounds 1–3 is
unchanged; round 4 collapses and Red's objective becomes nearly unreachable
unless they find a different collection path. The debrief then has a single
comparison to draw: *one configuration decision, taken by someone with the
authority to take it, changes the outcome of the whole campaign.* This is the
version to run second, with the same students, if you have four hours.

**Variant C — segmentation from round 1.** Let Blue start the 12-hour
segmentation in round 1 for free (the work was scheduled for next quarter and
somebody found the budget). Red's round 3 and 4 paths are then halved. Use this
to show that the structural fix is real but slow, and that "we would have
segmented eventually" is not an answer for the quarter the attacker chooses.

**Short version (90 minutes).** Drop rounds 1 and 5, start at round 2 with the
portal alerts already in Blue's queue, and end with the Coyle contradiction as
the final inject. Keep the debrief at 25 minutes and cut the reveal to the
three contrasts in §9.

**Small group (5 players).** One Red player runs all cards, Blue runs three
roles (analyst, IR lead, engineer) and drops comms/legal to a written inject
Blue must answer in one paragraph.

**Remote.** Log sheets as a shared spreadsheet with one tab per cell and White
holding edit rights on the adjudication tab. White reads alerts into a voice
channel per cell. Everything else works unchanged.

---

## 9. Debrief and reveal (40 minutes)

Structure it in four moves. Do not skip to the reveal; the game's value is in
the gap between what the students did and what they assumed.

**Move 1 — the public timeline (5 min).** Read White's timeline aloud, in the
three-word vocabulary. Ask the room where the *decision* points were, as
opposed to the events.

**Move 2 — each cell's one sentence (10 min).** Red states the single Blue
decision that would have cost them the operation. Blue states the thing they
assumed and never verified. Write both on the board; they are the lesson.

**Move 3 — the reveal (15 min).** Project `debrief-timeline.svg` and tell them
what happened, using `ORGANIZER-ANSWER-KEY.md`. The three contrasts to land:

1. **The detection existed.** Target's anti-intrusion software raised urgent
   alerts as the exfiltration malware was installed and updated; the security
   team neither acted on them nor let the tool delete the malware
   automatically [2]. A second product, the endpoint antivirus, flagged the same
   server around 28 November [2].
2. **The discovery came from outside.** Target's own account is that the company
   learned of the breach when the Department of Justice contacted it on 12
   December [2] — after the card networks had already seen the fraud. The
   assigned case study [1] says the same thing in one sentence: Target "did not
   become aware of the breach through its own detection systems, but through
   credit card companies".
3. **The vendor's story and Target's story do not agree.** The entry point is
   reported to have been credentials stolen from a refrigeration and HVAC
   subcontractor [6], and the vendor's own public statement the next day said
   its connection to Target was "exclusively for electronic billing, contract
   submission and project management" and that it does not remotely monitor or
   control HVAC systems [6]. Two accounts, both public, both plausible. Ask the
   room which one they would have put in the incident report, and what evidence
   they would have needed to choose.

**Move 4 — the transfer (10 min).** Four questions, one sentence each, around
the room:

* Which single decision in your organisation, if moved by one level, would have
  changed this outcome?
* What is your `possvc32.exe` — the artefact you would have to alert on, and do
  you already collect it?
* Who, by name and role, can turn your endpoint tool from alert to block? If
  nobody can, say so out loud.
* What will you change before the next peak season, and how will you know it
  worked?

**Close** with the political footnote, because it is the reason this case is in
a policy-school case book and not only a security one: within months of the
breach the US President signed an executive order accelerating the move to
chip-and-PIN cards [1][9], an initiative that named Target among the retailers
committing to it [8][10]. Policy followed the breach; it did not precede it.

---

## 10. Facilitator failure modes

* **"It was the vendor's fault."** It was the vendor's credentials. The vendor
  did not have access to 38,000 terminals, and the alerts that fired were
  Northline's. Redirect to who had authority over the access.
* **"PCI compliant, so we were fine."** Target was certified PCI DSS compliant
  in September 2013 [2]. Compliance certified the design; it did not watch the
  alerts.
* **"We would have caught it."** Ask for the hour count and the queue position.
  In the game the material alerts cost 7 hours to find among 14 per round; make
  them show the arithmetic.
* **Blue paralysis.** Some cells spend every hour triaging and never contain
  anything. That is a legitimate outcome — let it happen, then show them the
  log at the debrief: 70 hours spent, zero decisions.
* **Red gloating.** Red is not the winner of a security exercise; it is a
  pressure mechanism. If Red starts enjoying itself too much, remind them that
  the point of the game is the Blue debrief.
* **The one student who knows Target.** Pair them with the timekeeper and ask
  them to hold their knowledge. Then, in the debrief, ask them what the game
  left out — they will usually name the response failure before you do.

---

## 11. Checklist

- [ ] Two rooms or one room split by furniture; clock visible from both.
- [ ] Packs printed: participants 1 each, red cards, blue alerts (**White
      only**), blue actions, adjudication (**White only**), logs, AAR.
- [ ] White has read `ORGANIZER-ANSWER-KEY.md` in full, once, out loud.
- [ ] White has decided the EDR setting for this run and written it on the
      board where Blue can see it.
- [ ] Timer per round; a bell, a gong, or a loud voice.
- [ ] Public timeline board with five rows already drawn.
- [ ] Debrief citations to hand — the answer key prints the source numbers.
- [ ] Nothing in the room connects to the internet except the thing playing the
      timer.
