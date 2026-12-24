# Salesforce: hunting the consent-and-export campaign

Two telemetry sources matter, and they answer different questions:

| Source | Question it answers | Retention (typical) |
|---|---|---|
| `SetupAuditTrail` | "Who authorised or created a connected app, and when?" | 180 days (18 months on some editions) |
| `EventLogFile` (`API`, `RestApi`, `BulkApi`, `BulkApi2`, `Login`, `LoginAs`) | "What did the app actually do — how many rows, from where?" | 30–90 days depending on edition |

The 2025 campaign never broke Salesforce. It persuaded a human to consent to a
lookalike of Data Loader, then exported through the normal API [4]. So the
signal is **a new grant followed by a large export**, not a payload.

## 1. Grants worth waking up for

```soql
-- connected apps that appeared recently, with who created them
SELECT Id, Name, CreatedDate, CreatedById, ContactEmail, LastModifiedDate
FROM ConnectedApplication
ORDER BY CreatedDate DESC
LIMIT 50
```

```soql
-- authorisation events, including any not made from the admin console
SELECT CreatedDate, CreatedBy.Name, Action, Display, Section, DelegateUser
FROM SetupAuditTrail
WHERE CreatedDate = LAST_N_DAYS:30
  AND (Action LIKE '%Connected%' OR Action LIKE '%OAuth%' OR Action LIKE '%Consent%')
ORDER BY CreatedDate DESC
```

Red flags to encode as logic:

* a new app authorised by a non-admin user (user-consent allowed);
* app names that impersonate a vendor tool ("Data Loader", "My Ticket Portal",
  "Salesforce Connect") but whose `ContactEmail` is a webmail domain;
* a grant and a large export within minutes/tens of minutes of each other;
* a grant from an IP in a commercial VPN or Tor range — the FBI's FLASH lists
  Mullvad and Tor exits for this campaign [5].

## 2. Exports worth waking up for

`EventLogFile` rows must be downloaded (the row holds a pointer to a CSV).
Enumerate first:

```soql
SELECT Id, EventType, LogDate, LogFileLength, Interval
FROM EventLogFile
WHERE LogDate = YESTERDAY
  AND EventType IN ('API','RestApi','BulkApi','BulkApi2')
ORDER BY LogFileLength DESC
```

Then fetch each `LogFile` (REST `/services/data/vXX.0/sobjects/EventLogFile/<Id>/LogFile`),
parse the CSV, and alert on:

| Signal | Why | Caveat |
|---|---|---|
| Rows returned in one session above your 99th percentile | bulk exfiltration | reporting tools and backups do this too — whitelist service accounts by app ID, not by name |
| `BulkApi` job queries on `Account`, `Contact`, `Lead`, `Case`, `User` | the classic exfil set | a data-warehouse sync looks identical; scope to new app IDs |
| Export from a VPN/Tor ASN or a hosting provider | the campaign's infrastructure | some staff travel with VPNs; correlate with a fresh consent |
| Session with `LoginAs` or `IsActivationRequired` anomalies | consent abuse often reuses an existing session | validate field names in your org |

Starter logic in pseudo-SIEM (map the field names to your log pipeline):

```
from EventLogFile where EventType in (API, RestApi, BulkApi)
join ConnectedApplication on ConnectedAppId
where app.CreatedDate > now - 14d
  and session.RowsProcessed > 50_000
  and (session.ClientIp in vpn_or_tor_ranges or hour(session.Timestamp) not in business_hours)
```

## 3. The containment question students always get wrong

Revoking a connected app does **not** necessarily invalidate refresh tokens
already issued; rotating the user's password does **not** revoke app tokens;
and de-authorising one user does not stop the app acting for another. The
containment checklist for this case:

1. Disable the app (`ConnectedApplication` → `IsAdminApproved = false` /
   delete), then confirm token revocation in the IdP, not only in Salesforce.
2. Revoke all sessions for affected users; check `LoginAs` for impersonation.
3. Rotate any secret the app could read (named credentials, integration users).
4. Check for a second app created by the same actor — the campaign staged
   infrastructure ahead of the call.

## 4. Hardening that would have prevented it

* Restrict user consent to approved apps (Setup → OAuth and Connected Apps →
  "Admin approved users are pre-authorized", and disable user-driven installs
  where possible).
* Alert on any new connected app, full stop. In most orgs the volume is low.
* Treat vendor "support calls" that ask a user to authorise anything as a
  security event; script the helpdesk response.
* Keep SaaS API logs long enough to answer a question 90 days later. Many
  victims cannot reconstruct the export because the log expired.

## References

[4] GTIG, *The Cost of a Call* — attack chain, Data Loader abuse, infrastructure.
[5] FBI FLASH CSA-2025-250912 — indicators and campaign separation.
[3] Sekoia — 2025 narrative, Drift and Gainsight token abuse, claim inflation.
