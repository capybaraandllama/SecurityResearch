# Tabletop: "The call at 08:40"

A three-hour incident-response tabletop for 4–6 students, built from the 2025
UNC6040 vishing campaign [4] and the 2026 Oracle PeopleSoft wave [6][7].
It is paper-only: no systems, no live data.

**Learning objective:** practise the decisions that the ShinyHunters campaigns
actually force — consent revocation, token scope, extortion comms, law
enforcement contact and harassment handling — under time pressure and with
incomplete information.

---

## Setup

**Roles (minimum four):**

| Role | Owns |
|---|---|
| SOC analyst (L1/L2) | alerts, triage, evidence capture |
| IR lead | decisions, timeline, containment |
| IT/identity engineer | Salesforce, Entra/Okta, MFA, token revocation |
| Comms/legal liaison | regulator, customers, law enforcement, press |
| (optional) Executive | approves payment/no-payment, outage, disclosure |

**Materials:** a whiteboard or shared doc with a timeline column, the injects
below (read one at a time), and the source pack in `../sources/` for
verification. Facilitator keeps the clock and does not answer questions the
injects do not answer.

**Ground rules:** decisions must be recorded with a timestamp and a named
owner. "We would call someone" is not a decision; "we revoke all connected
apps at 09:15, accepting the reporting outage" is.

---

## Inject 1 — 08:40, Monday

> A user in the finance team received a call from "Salesforce support" about a
> data synchronisation error. They were walked through
> Setup → Connected Apps → authorising "My Ticket Portal", and read out a
> six-digit connection code. The call lasted 11 minutes. The user says the
> caller knew their manager's name and their open ticket numbers.

**Questions for the table:**
1. What is the first artifact you pull — the user's story, the Salesforce
   SetupAuditTrail, the connected-app list, or the identity provider logs? Why?
2. Who can revoke the app, and how long does it take in your organisation?
3. What would make you treat this as benign (a real support call)?

---

## Inject 2 — 09:25

> The connected-app list shows an app created four days earlier by a user
> account in a different business unit, named "My Ticket Portal", with
> OAuth scopes covering `api`, `refresh_token` and `offline_access`. The
> SetupAuditTrail shows the app was authorised 14 minutes ago by the finance
> user. The identity provider shows the same session logging in from a Mullvad
> VPN exit in the Netherlands.

**Questions:** revoke globally or per-user? What breaks? Do you preserve the
session token before revoking, and how? What is your evidence-handling rule for
a SaaS tenant where the attacker may still hold a refresh token?

---

## Inject 3 — 10:05

> A bulk API export is running: 2.1 million records from the Accounts and
> Contacts objects, initiated by the connected app, from a Tor exit node. It
> started 40 minutes ago and is 60% complete.

**Questions:** kill the session, throttle the API, or let it finish to size the
breach? Who decides? What is the regulator notification clock in your
jurisdiction, and does it start at "suspected" or "confirmed"?

*Facilitator note:* the real campaign exported data through the normal API
under a consenting app [4]. There is no malware to find; the "compromise" is a
permission.

---

## Inject 4 — 11:30

> An email arrives: `shinycorp@tuta[.]com`. It demands 40 BTC within 72 hours,
> attaches a 200-row sample of real customer records, and threatens to publish
> everything on a leak site and to contact your customers' executives
> directly.

**Questions:** who reads it first? Do you reply at all? What does legal need
before you engage? What is your policy on paying, and who owns that decision?

*Facilitator note:* Salesforce publicly refused to pay in October 2025 and the
group escalated to a leak site anyway [3]. Payment is not a control; it is a
purchase with no guarantee.

---

## Inject 5 — 13:00 (after lunch — deliberately)

> The leak site lists your organisation with a countdown. Two other victims
> from your sector are listed. A journalist emails asking to confirm "one
> billion records".

**Questions:** what number do you publish, and with what caveat? How do you
handle the claim inflation problem [3][8]? Who speaks to the journalist?

---

## Inject 6 — 15:10

> A board member's spouse receives a text message containing the family's home
> address and a threat. Local police receive a swatting call about a hostage
> situation at the same address.

**Questions:** what changes in the response plan? Who owns executive
protection? What do you tell staff, and how do you stop rumours? What evidence
do you preserve for law enforcement?

*Facilitator note:* this is not hypothetical escalation. The FBI's May 2026 PSA
documented family threats and swatting, and the group's Telegram account
offered payment for the deaths of named researchers in 2025 [2][8].

---

## Inject 7 — 16:00

> The FBI (or your national cybercrime unit) asks for a call. They want logs,
> the ransom email headers, and a statement about whether you have paid.

**Questions:** who joins? What do you disclose, and what do you withhold on
legal advice? If you have paid, what are your obligations? What do you ask them
for in return?

---

## Inject 8 — 17:00, optional "second wave"

> The group emails again: they say the first demand was a mistake, they have
> "only" 400,000 records, and they will accept 8 BTC. A second email claims they
> also have your internal wiki.

**Questions:** does the inconsistency change your assessment of the claim? How
do you verify the "internal wiki" claim without giving them a confirmation
oracle? What does this tell you about the group's internal discipline?

*Facilitator note:* the 2026 indictment alleges exactly this kind of
misrepresentation — extortion for data stolen by others, claims of compromise
that did not happen, and lying to co-conspirators about amounts collected [1].

---

## Debrief (20 minutes)

Each participant answers in one sentence:

1. The decision I would make differently.
2. The evidence that would change my mind.
3. The control that would have prevented Inject 1.
4. The thing we assumed that we never verified.

---

## Marking rubric (30% of the case-study mark)

| Criterion | Weight | What good looks like |
|---|---|---|
| Decision log discipline | 20% | Timestamped, owned, reversible where possible, with the trade-off stated |
| Evidence handling | 20% | Session/token preservation before revocation, hashes, chain of custody, no re-victimisation |
| Technical accuracy | 20% | Correct understanding of OAuth consent, token revocation, API export logging; no invented fields |
| Comms and legal | 20% | Regulator clock handled correctly, claim inflation caveated, no unauthorised engagement with the actor |
| Harassment response | 10% | Named owner, family safety, staff comms, law-enforcement liaison |
| Reflection | 10% | Specific, falsifiable, not "communicate better" |

---

## Facilitator notes

* Keep the group from jumping to "pay" or "don't pay" in Inject 4; the useful
  discussion is who owns the decision and what evidence they need.
* If a team asks for a tool, ask what question the tool answers. The campaign
  leaves almost no host artefacts; most of the evidence is SaaS-side.
* Push on the **"we revoked it, so we are fine"** reflex: refresh tokens,
  delegated scopes and integration users outlive a password reset.
* Close by reading the DOJ presumption-of-innocence paragraph aloud [1]. The
  people in the indictment are defendants, not convicted; the tabletop is about
  behaviour, not about them.
