# Detection pack — ShinyHunters campaigns

Four artefacts, one per layer where this actor leaves evidence:

| File | Layer | Covers |
|---|---|---|
| [`salesforce.md`](salesforce.md) | SaaS audit + API telemetry | 2025 vishing/OAuth export, Drift-style token abuse |
| [`identity.md`](identity.md) | IdP (Entra ID, Okta) | consent grants, impossible travel, MFA-fatigue patterns |
| [`peoplesoft.md`](peoplesoft.md) | Web tier + host | CVE-2026-35273, `/PSEMHUB/` and `/%50SEMHUB/`, JSP drops |
| [`suricata_peoplesoft.rules`](suricata_peoplesoft.rules) | Network | the same request shapes on the wire |
| [`sigma_meshcentral_agent.yml`](sigma_meshcentral_agent.yml) | Endpoint | MeshCentral agent used for staging in the June 2026 wave |

## Honesty about testing

* The Suricata and Sigma files are syntax-checked and parse cleanly; the Sigma
  file is validated as YAML. They have **not** been fired against a live
  Salesforce/PeopleSoft estate, because that needs an enterprise tenant this
  repo does not have.
* The SaaS queries are written against documented objects (`EventLogFile`,
  `SetupAuditTrail`, `ConnectedApplication`; `SigninLogs`, `AuditLogs`) but
  **field names drift between releases**. Treat the column names as a starting
  point and run `SELECT ... LIMIT 1` in a sandbox first. A query that errors is
  a query that alerts nobody.
* The encoded-path variants are the interesting ones. If your WAF or IDS
  normalises before matching, a rule on `%50` will never fire — test with
  `curl --path-as-is`.

## What "good" looks like for this actor

The campaigns in this case study rarely produce malware on the endpoint. The
evidence is:

1. **A consent record** (who authorised which app, from where, when).
2. **An API export** that is large, off-hours, or from an unusual ASN.
3. **A token that still works** after the obvious containment step.

If your detection strategy starts and ends at "malware", this actor is
invisible. That is the teaching point.
