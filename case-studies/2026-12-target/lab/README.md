# The lab — a wargame, not an exploit range

This case has no vulnerability to run. The incident was an abuse of legitimate
access plus an unnoticed alert queue, so the hands-on component is a **two-sided
wargame**: a Red cell that plays the intrusion, a Blue cell that plays the
retailer's security function, and a White cell that adjudicates from the
historical record.

Start here: [`wargame/README.md`](wargame/README.md) for the file map, then
`wargame/ORGANIZER-GUIDE.md` if you are running it.

## What it takes to run

* 6–10 participants, one facilitator (two is better).
* 3 hours 20 minutes of table time plus a 40-minute debrief.
* Printing: participant pack, red cards, blue actions, two log sheets, two AAR
  sheets. The alert queue and the adjudication table stay with the facilitator.
* Nothing else. No VMs, no containers, no cloud accounts, no malware.

## Why not an exploit lab

Because the exploitable thing in this case was a permission: a vendor account
that could reach further than anyone had written down, and an endpoint agent
licensed to notice and configured not to act. Building a range to "exploit" that
would teach the participants that the interesting part is the payload. It was
not. The interesting part is the twelve days between the first urgent alert and
the phone call from the Department of Justice.

## If you want a technical companion

The detection content that would have mattered here is worth writing as an
exercise, and it is left as one of the study's exercises rather than shipped
pre-written: a rule for a new privileged account created minutes after a new
service account, and a rule for a process writing a multi-megabyte file on a
POS terminal outside a maintenance window. Both are cheap to write, both are
hard to tune, and both are directly traceable to a paragraph in the Senate
record.
