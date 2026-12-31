# References — Rackspace Spot breach and wind-down, November–December 2026

Annotated bibliography for `SUMMARY.md`. Numbers match the file numbers in `sources/index.csv`,
so `[1]` is `sources/01-bc-notification-2026-11-21.md`.

**The hierarchy here is unusual, and worth stating before the list.** For the 2022 Hosted Exchange
incident the company published 34 dated announcements and three SEC filings. For this one there is
**no primary document that survives in public**: the customer notification was never posted on a
public web page, the status page that carried the wind-down notice no longer resolves [8], and no
SEC filing followed [9]. The closest thing to a primary source is the notification's own wording,
which exists here only as quotations inside reporting. Every claim in `SUMMARY.md` is therefore
marked for how it reached us, and the quotations are attributed to the outlet that printed them.

---

**[1] Rackspace Spot breach let hackers access customer Kubernetes secrets**
*BleepingComputer, Lawrence Abrams, 2026-11-21.*

The first published account, built from a customer notification the outlet obtained. It carries the
notification's own sentence about the intrusion window — "On 17 November 2026 (about 00:20–22:00
UTC), an unauthorized party used leaked credentials to access parts of Rackspace Spot" — the list of
what the actor could do (act as legitimate users, create pods, read Kubernetes Secrets, list nodes
and volumes), the remediation Rackspace says it performed, the actions customers were told to take,
and the indicators: IP `23.224.79.106`, range `23.224.0.0/15`, and the pod and object prefixes `i1`,
`glm-` and `probe`. It also records that BleepingComputer asked how many customers were affected and
whether data was stolen, and received no answer. **Use it for:** the technical facts and the IOC
list. **Limit:** the notification is quoted, not reproduced; the outlet's own framing is not
Rackspace's.

**[2] Rackspace shuts down Spot cloud platform after security breach**
*BleepingComputer, Lawrence Abrams, 2026-11-24.*

The wind-down, from a second customer notification: "Following a review of the situation, Rackspace
has made the decision to wind down the Rackspace Spot service", the 8 December 2026 17:00 Central
deadline, termination of remaining workloads and loss of access to data. It adds facts the first
article does not have: the administration console was disabled while the platform was secured,
service was restored on 21 November after an extended outage, the affected environment is segmented
from Rackspace's core infrastructure, the company says it has found no evidence of access to core
systems or other customers' environments, and **all** Spot customers — not only notified ones — were
told to treat tokens, kubeconfigs and Secrets as compromised. **Use it for:** the shutdown terms and
the scope of the advisory. **Limit:** same as [1].

**[3] Rackspace pulls plug on Spot cloud service after security breach**
*The Register, 2026-11-26.*

Independent reporting that puts the duration at "almost 22 hours" and quotes the notification's
sharpest sentence: "With that access, they could have read any Secret in an affected user's
clusters, and any Spot API token or refresh token that user held." It also describes the customer's
position plainly — migrating workloads and rotating credentials at the same time, on two weeks'
notice. **Use it for:** corroboration of [1] and for the two-weeks framing.

**[4] Rackspace winds down Spot cloud service after security incident**
*Data Center Dynamics, November 2026.*

Quotes the status-page notice verbatim — "Following the recent security incident affecting Rackspace
Spot... On the wind-down date, any workloads still running will be terminated. After that date, data
will no longer be accessible" — and explains what Spot was: an open market in which users bid for
machines. **Use it for:** the company's own shutdown wording, which is otherwise only on a page that
no longer exists [8]. **Limit:** secondary, and the page it quotes cannot now be checked.

**[5] Rackspace forced to shut down Spot cloud platform following security breach**
*TechRadar Pro, November 2026.*

A summary of the same two notifications, consistent with [1]–[3]. Used only as a third outlet for
the wording, to make sure a quotation is not one reporter's paraphrase.

**[6] Rackspace to shut down Spot cloud platform following security breach**
*SC Media, SC World brief, November 2026.*

A short brief that explicitly relays BleepingComputer. **Use it for:** one fact stated more plainly
than elsewhere — that service was restored on 21 November after the console was taken offline — and
for the note that some customers asked Rackspace to reconsider. **Limit:** tertiary; where it is the
only source, `SUMMARY.md` says so.

**[7] Rackspace Technology Introduces Rackspace SPOT**
*Rackspace Technology press release, 2024-03-19.*

The launch, in the company's own words: "the world's only open market auction for cloud servers",
capacity delivered as "turnkey, fully managed Kubernetes clusters", aimed at cost-sensitive
workloads. **Use it for:** what the product was and how long it existed — two years and eight months
between launch and termination. It is also the only Rackspace-authored document in this set.

**[8] Rackspace Spot's own web presence — no longer in DNS** — *checked 2026-12-31.*

Not a source. `spot.rackspace.com` and `status.spot.rackspace.com` both fail to resolve, 23 days
after the service was switched off. The status page that carried the wind-down notice cannot be
read any more, which is why [4]'s quotation of it matters.

**[9] No SEC disclosure in the 2026 filing record** — *checked 2026-12-31.*

Not a source. EDGAR's filing index for Rackspace Technology between 10 November and 31 December 2026
holds no Form 8-K about the incident: the two 8-Ks in that window predate it or concern a share
purchase agreement. Two readings are possible — the product was too small to require disclosure, or
one is still to come — and this study does not choose between them.

---

## What is not in this list, and why

- **A Rackspace-authored account of the incident.** None exists in public. The company published no
  blog, no advisory and no filing; its words survive only as quotations in [1]–[4].
- **The customer notification itself.** Two outlets say they obtained it; neither reproduces it in
  full. The study quotes what they printed and says so each time.
- **The affected-customer count.** BleepingComputer asked and got no answer [1]; nothing since has
  put a number on it. The study does not invent one.
- **The LowEndTalk thread and the Reddit comments** where customers and Platform9's co-founder
  discussed the outage. Community sources: quoted nowhere in `SUMMARY.md`, though [1] references the
  Reddit discussion for the reason the console was taken offline.
- **A dozen SEO pages that paraphrase [1] under their own bylines.** Not cited anywhere.
