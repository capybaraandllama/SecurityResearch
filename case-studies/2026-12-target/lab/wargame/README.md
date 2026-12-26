# Wargame — "Seven Days in November"

A two-sided, five-round wargame built on the 2013 Target card-data breach.
Fictional retailer, real mechanism, paper only.

| File | Who holds it | What it is |
|---|---|---|
| `PARTICIPANT-PACK.md` | everyone | scenario, rules, red capability cards, blue action list, injects, ground rules — the alert queue is deliberately not in it |
| `ORGANIZER-GUIDE.md` | **White only** | setup, briefings, running sheet per round, adjudication method, scoring, variants, debrief script |
| `ORGANIZER-ANSWER-KEY.md` | **White only** | the historical ground truth round by round, the three contrasts, the disputed parts, strong-vs-weak blue answers, citations |
| `red-cards.csv` | Red | 12 capability cards with OP cost and detection risk |
| `blue-alerts.csv` | **White only** | the 12 alerts, which are material, which are noise — hand these out round by round |
| `blue-actions.csv` | Blue | 11 actions with hour cost and business cost |
| `adjudication.csv` | **White only** | the rule table: red card × blue posture → EFFECT / SIGNAL / EXPOSED |
| `decision-log-template.csv` | both cells | the log every decision goes in |
| `AAR-TEMPLATE.md` | both cells | the one-page after-action review they hand in |
| `scenario-clock.svg` / `.png` | everyone | the five rounds, the clock strip and the injects — safe to project at the table |
| `debrief-timeline.svg` / `.png` | **White only** | the historical timeline: attacker phases, the defender signals, the twelve-day band |
| `cards/` | one deck per cell | printable card decks — red capability, blue actions, White alerts — generated from the CSVs; `cards/README.md` has the print settings |

Read `ORGANIZER-GUIDE.md` first if you are running it. If you are playing, read
`PARTICIPANT-PACK.md` and nothing else.

## Why the game is fictionalised

The company, the store count and the alert IDs are invented so that the outcome
is not pre-known and no participant can win by having read the incident
summary. Every mechanism in the game is drawn from the public record on Target,
and `ORGANIZER-ANSWER-KEY.md` §6 maps each inject back to the document it came
from. Nobody should leave thinking they played a guessing game about a famous
breach; they should leave having made the same decisions with the same
information.

## Lengths

* Full: 3h20 plus 40 minutes debrief, 6–10 players.
* Short: 90 minutes, rounds 2–4 only.
* Variants (one setting changed; segmentation granted early) are in
  `ORGANIZER-GUIDE.md` §8.

Educational use only. Nothing here is an instruction for testing a system; the
scenario is played on paper and the "red cell" is a set of index cards.
