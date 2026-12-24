# Identity providers: consent, sessions and the vishing signature

The 2025–26 campaigns pivot through SSO (Okta, Entra ID, Google Workspace) into
SaaS [3][4][7]. Three behaviours are worth alerting on, in order of signal
quality.

## 1. Consent / app registration by a human under pressure

### Microsoft Entra ID (KQL, Sentinel / Defender XDR)

```kql
// Application consent grants, with the consenting user and client app
AuditLogs
| where TimeGenerated > ago(30d)
| where OperationName in ("Consent to application",
                          "Add service principal",
                          "Add app role assignment grant to user",
                          "Add OAuth2PermissionGrant")
| extend App = tostring(TargetResources[0].displayName)
| extend Actor = tostring(InitiatedBy.user.userPrincipalName)
| project TimeGenerated, OperationName, App, Actor,
          Result = tostring(Result), IP = tostring(InitiatedBy.user.ipAddress)
| order by TimeGenerated desc
```

What to score: first-time app, non-admin actor, new client app ID seen in the
tenant within the last 7 days, or consent from an IP that also appears in
sign-in logs from a VPN/ASN you do not use.

### Microsoft Entra ID — the session that follows

```kql
SigninLogs
| where TimeGenerated > ago(30d)
| where ResultType == 0
| extend Method = tostring(AuthenticationDetails[0].authenticationMethod)
| where Method in ("Previously satisfied", "Single-factor authentication")
| summarize count(), min(TimeGenerated), max(TimeGenerated)
          by UserPrincipalName, AppDisplayName, IPAddress, tostring(Location)
| where count() > 0
| order by max_TimeGenerated desc
```

`Previously satisfied` is the "the session was already good" path that
vishing abuses: the attacker never needs the password if the victim hands over
a code or approves a push. Look for a new `AppDisplayName` (the target SaaS)
paired with an IP that never appears for that user before.

### Okta (System Log API / Splunk)

```
index=okta eventType IN ("app.oauth2.as.authorize","app.oauth2.token.grant",
                         "application.lifecycle.create","user.session.start")
| stats count values(client.ipAddress) as ips values(actor.alternateId) as who
        by displayMessage, target.displayName
| where count > 0
```

The Okta equivalent of the "consent" event is `app.oauth2.as.authorize`
(authorisation server grant). A grant by a non-admin to a newly created app,
minutes before a bulk API export, is the whole campaign in two events.

## 2. MFA fatigue and helpdesk social engineering

The campaign impersonated IT support on the phone [4]; the technical residue
is a burst of push notifications, then a success. Alert on:

* ≥3 denied push notifications for one user in 10 minutes, followed by a
  success (`ResultType 500121` = authentication failed / user declined in
  Entra; map equivalents in Okta);
* a successful sign-in from a new ASN within 30 minutes of a helpdesk ticket
  created for that user (join your ITSM data — most orgs never do);
* a password reset followed immediately by a sign-in from a new location.

## 3. Token and integration inventory

You cannot detect abuse of an integration you have not listed. Minimum
inventory for the Salesforce case:

* every connected app: owner, scopes, last used, created date;
* every OAuth refresh token issued in the last 90 days, with the app and user;
* every integration user and its login IP ranges (Drift and Gainsight abuse
  looked like the integration doing its job [3]).

## False-positive discipline

| Alert | Common benign cause | How to reduce noise |
|---|---|---|
| New connected app | a pilot the business forgot to tell you about | require a ticket ID in the app's description; alert only when absent |
| Bulk export | scheduled warehouse sync | baseline by app ID and hour, alert on deviation |
| VPN sign-in | travelling staff, corporate VPN egress | use your own egress list as an allow-list, alert on the rest |
| Push burst then success | flaky phone, user retries | alert only when the IP changes between attempts |

## References

[3] Sekoia — 2025–26 structure and campaigns; [4] GTIG — vishing chain and
infrastructure; [5] FBI FLASH — indicators; [7] GTIG — SSO pivot description.
