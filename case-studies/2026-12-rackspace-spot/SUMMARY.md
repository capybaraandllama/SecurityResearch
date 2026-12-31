# Rackspace Spot: leaked credentials, a week of decisions, and a product switched off

**Cited summary — step one of a case study.** November–December 2026. Claims are numbered to
`references.md`, whose numbers are the file numbers in `sources/`; the machine-readable sequence is
`timeline.csv`. No lab is written yet.

*Last research pass: 2026-12-31.*

---

## 1. What happened

Rackspace Spot was a small Rackspace product, launched in March 2024, that auctioned cloud servers
and delivered them as managed Kubernetes clusters [7]. On 17 November 2026, between about 00:20 and
22:00 UTC, someone used **leaked credentials** to get into parts of the platform and act as a
legitimate user in some customer organizations: creating pods, reading Kubernetes Secrets, listing
nodes and volumes [1][3]. Rackspace found out the next day, from a customer [1][2].

Within a week it had revoked tokens, removed the pods it could find, told customers to rotate
everything, and announced that the service would be **shut down**: workloads terminated and data
unavailable from 8 December 2026 at 17:00 Central, two weeks after the notice [2][4]. The product's
own web presence stopped resolving before the year was out [8].

Nobody has said how the credentials leaked, how many customers were affected, or whether anything
was taken [1]. No SEC filing followed [9]. What is public is a technical notification, a shutdown
notice, and reporting that quotes both.

## 2. The mechanism, in the only words that survive

There is no vendor advisory for this incident and no status page left to read [8]. Everything
technical comes from the customer notification, as printed by several outlets [1][2][3][5]:

> "On 17 November 2026 (about 00:20–22:00 UTC), an unauthorized party used leaked credentials to
> access parts of Rackspace Spot." — the notification, quoted in [1]

> "With that access, they could have read any Secret in an affected user's clusters, and any Spot
> API token or refresh token that user held." — the notification, quoted in [3]

Three things follow from those two sentences, and they are the whole of the incident's technical
content:

1. **No vulnerability was exploited.** The actor used the platform's own API and console as a user
   would, which is why the actions Rackspace lists are ordinary Kubernetes verbs — create pods, read
   Secrets, list nodes, list volumes [1] — and why no CVE exists to teach. The control that failed
   was identity, not code.
2. **The blast radius is credentials, not data.** Reading a cluster Secret yields database
   passwords, API keys and tokens for services outside the platform [1]; reading a Spot API token or
   refresh token yields the customer's own automation path back in [3]. The customer's real exposure
   is therefore everything those credentials opened, which is why the advice was to review logs
   "dating back to November 16" for databases, container registries, Git repositories, cloud storage
   and third-party services [2].
3. **The observable is the audit log.** Pods created with recognisable prefixes (`i1`, `glm-`,
   `probe`) from an address in `23.224.0.0/15` [1][2] are the artefacts Rackspace handed customers —
   a detection problem in the Kubernetes API audit stream, not in a web request.

**What the wording does and does not say.** "Leaked credentials" names a mechanism, not a cause: no
public statement distinguishes credentials stolen from a customer environment from credentials
stolen from Rackspace itself, or says whether they were reused, shared, or never rotated. The
notification says the actor "may have read cluster Secrets and files on storage volumes" [2] —
"may" is doing real work there, and a study must not upgrade it to "stole customer data".

## 3. The response, as a sequence of decisions

| Phase | When | Decision, and its cost |
|---|---|---|
| Learn | 18 Nov, from a customer report [1][2] | Rackspace did not detect this itself. The first witness was a customer. |
| Lock down | 18–21 Nov [2][6] | Access to the administration console was disabled while the platform was secured — which also stopped customers from rotating the credentials they had just been told were at risk. Service came back on 21 November. |
| Notify and remediate | 21 Nov [1] | Revoke affected tokens and sessions, remove the pods, rotate keys. Customers told to reissue API tokens, replace refresh tokens, re-download kubeconfigs, rotate Secrets, and hunt logs back to 16 November. |
| Escalate beyond the affected set | 24 Nov [2] | *Every* Spot customer, notified or not, told to treat tokens, kubeconfigs and Secrets as compromised — an acknowledgement that the affected set was not known precisely. |
| End the product | 24 Nov, effective 8 Dec [2][4] | "Following a review of the situation, Rackspace has made the decision to wind down the Rackspace Spot service. This decision is being made to provide a clear path forward for customers." Two weeks to migrate and retrieve data; then workloads terminated and data gone. |

The ordering is the lesson. Locking the console was right for containment and wrong for recovery,
because the thing every customer now needed to do — rotate — required the console. And the final
decision was not an incident-response decision at all: it was a commercial one, taken within a week
of the incident, on a product that was two years and eight months old [7].

## 4. Impact, and the size of what is not known

| Quantity | Value | Source |
|---|---|---|
| Duration of unauthorized access | about 22 hours, 17 Nov 00:20–22:00 UTC | [1][3] |
| Time to discovery | about a day, from a customer report | [1][2] |
| Time from discovery to product end | 20 days | [1][2] |
| Notice given to customers to migrate | 14 days (24 Nov → 8 Dec) | [2][4] |
| Customers affected | **not disclosed** | [1] |
| Data confirmed stolen | **not disclosed**; "may have read" Secrets and volume files | [2] |
| Financial impact | **not disclosed**, and no SEC filing to read | [9] |
| Service life | 19 March 2024 → 8 December 2026 | [7][2] |

The gaps are not accidents of research. Rackspace was asked how many customers were affected and
whether data was taken; it did not answer [1]. A case study built on this incident has to teach the
gaps as a feature: an incident whose numbers are all private is the normal case, and the reasoning
has to work without them.

## 5. What is disputed, unresolved, or only claimed

- **How the credentials leaked.** Unstated anywhere. Any account that supplies a cause — phishing,
  an infostealer on a customer laptop, a support-system compromise — is guessing. `SUMMARY.md`
  supplies none.
- **Whether customer data was taken.** "May have read" [2] is the strongest public statement. The
  absence of a data-theft claim is not evidence of absence, and the absence of a count is not
  evidence that few were affected: the advisory to *all* customers points the other way [2].
- **Who built the platform.** Reporting and [1]'s citation of a Reddit comment describe Spot as
  co-developed with Platform9, whose co-founder explained why the console was disabled. That is a
  community source about the vendor's architecture; it is labelled, not relied on.
- **Why the product died.** Rackspace says the wind-down gives customers "a clear path forward" [2].
  Whether the platform was already unviable — an auction market for preemptible compute is a hard
  business — cannot be settled from public sources, and students should be allowed to argue it.
- **Whether a disclosure was owed.** No 8-K followed [9]. The product was small; whether it was
  material is a judgement, and the study presents it as one.

## 6. The record is gone, and it went quickly

Twenty-three days after the service was switched off, `spot.rackspace.com` and
`status.spot.rackspace.com` no longer resolve [8]. The status page on which the wind-down notice was
posted cannot be read; the notification customers received was never published. Two of the sentences
this study quotes most — the intrusion window and the warning about Secrets and tokens — exist in
public only because two reporters printed them [1][3].

That is the argument for the archive in `sources/`, and it is a stronger version of the argument
than the 2022 Hosted Exchange case supports: there, the primary record survived and the vendor's
pages decayed; here, the primary record never existed in public at all.

## 7. What kind of case study this supports

**Recommendation: a hands-on Kubernetes detection lab, with the shutdown decision as its tabletop
half. Not an exploit lab, and not a reading.**

Why this incident and not another:

- **The TTPs are replayable in minutes on a laptop.** Everything the actor did is an ordinary
  Kubernetes API call: create a pod, read a Secret, list nodes, list volumes [1]. A local cluster
  (k3d, kind or k3s) with audit logging enabled can be made to produce exactly that sequence, with
  the prefixes `i1`, `glm-` and `probe` and the address block `23.224.0.0/15` [1][2] in the log. A
  student can be handed the log and the IOCs and asked to find the intrusion — a real detection task
  with a real answer.
- **The detection surface is the interesting part of Kubernetes security.** Audit policy design,
  what `get secrets` looks like when it is legitimate, why `list` on nodes and volumes is a
  reconnaissance tell, and how a default cluster's audit log is not enabled at all. This is the
  material the incident actually contains.
- **The decision half is short and sharp.** Four questions, all sourced: do you take the console
  offline knowing it blocks rotation [2][6]? Do you tell every customer or only the affected ones
  [2]? Do you give two weeks to migrate [4]? Do you kill the product [2]? A single-round tabletop
  with the four decisions and the sourced answers is a better class hour than a five-round game, and
  it fits an incident this thin.
- **What it refuses to teach is also a lesson.** There is no CVE, no exploit chain, no attacker
  infrastructure beyond one IP range, and no numbers. A study has to be honest that most real
  incidents hand you a paragraph and a deadline.

**What the study now contains**

1. `lab/LAB-GUIDE.md` — the 90-minute lab: boot a real `kube-apiserver` and `etcd` as unprivileged
   processes with the audit policy this case needs, play the intruder with a legitimate credential,
   then find the intrusion from the log alone. Seven exercises, weighted, with the answers written
   into the guide.
2. `lab/detection/` — the audit policy (with the reasoning for each level), the RBAC that models the
   stolen credential, the replay, a triage script with 13 self-test assertions, two Sigma rules —
   one behavioural, one indicator-based and deliberately breakable — the hunting queries with the
   output each produced, and two logs: one real capture and one synthetic run with the indicators
   removed. `lab-validate.sh` proves the parts hold together.
3. Still to write: `lab/TABLETOP.md` — the four decisions in §3, with the sourced answer for each
   and one deliberately uncomfortable inject: the customer who cannot rotate because the console is
   down. The guide's Part 5 carries those questions as exercises in the meantime.
4. Discussion: "leaked credentials" as a non-cause, and whether a 14-day migration deadline is
   treatment of customers or of the company's own risk.

**Alternatives, and why they are weaker.** An exploit lab has nothing to build — there is no
vulnerability, which is the point of the incident. A data exercise has no data: the financials were
never disclosed [9]. A pure reading would waste the one thing this case has that most do not: an
attacker's actions expressed entirely in API verbs that a student can reproduce and detect.

## 8. Open questions for the instructor

1. Is a Kubernetes detection lab within reach of the module's lab time, or does this become a
   demonstration plus the tabletop? The audit-policy work alone is an hour of a student's first
   cluster.
2. Should the lab use the real IOCs (`23.224.79.106`, the prefix list) or fictionalise them? Real
   IOCs teach the shape of a hunting query; fictional ones stop a student treating the exercise as
   current threat intel.
3. Does this incident sit beside the 2022 Hosted Exchange case as a pair — same vendor, same
   "shut it down" ending, four years apart — or is one of them enough?

---

*Educational use only. Nothing here is a live target: the platform no longer exists and no
vulnerability is described.*
