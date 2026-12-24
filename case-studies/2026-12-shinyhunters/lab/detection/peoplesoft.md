# Oracle PeopleSoft: CVE-2026-35273 and the `/%50SEMHUB/` workaround

Two waves to detect, plus the artefacts Mandiant published:

| Wave | When | Signature |
|---|---|---|
| Zero-day, education-heavy | 27 May – 9 Jun 2026 | POSTs to `/PSEMHUB/hub`, MeshCentral agents in staging, `fanout.sh` |
| Renewed, global | from ~late Sep 2026 | the same, via `/%50SEMHUB/` to dodge string-matching WAF rules; web shells on dozens of hosts |

Sources: [6] for the first wave and the remediation list, [7] for the WAF
bypass, [14] for independent confirmation.

## 1. Web-tier log checks (PIA / Weblogic access logs)

Search for POSTs from external addresses to the Environment Management Hub and
the integration gateway:

```
POST /PSEMHUB/hub
POST /PSIGW/HttpListeningConnector
POST /%50SEMHUB/hub            <- URL-encoded capital P; decodes to /PSEMHUB/
POST /%50%53%45%4D%48%55%42/   <- full encoding, same target
```

Why the encoded form matters: "many WAF and reverse proxy rules match the
literal path before URL decoding, while the PeopleSoft application server
decodes the request and routes it to the vulnerable servlet" [7]. Any rule, log
search or dashboard that only greps `/PSEMHUB/` is blind to the September wave.

Practical query (adapt to your log format — this is a shape, not a vendor
parser):

```bash
# PIA access log: count external POSTs to the hub, decoded path only
zcat access.log.*.gz | awk '$6 ~ /POST/ && ($7 ~ /PSEMHUB/ || $7 ~ /%50SEMHUB/ || $7 ~ /%50%53%45%4D%48%55%42/)' \
  | grep -v '^10\.' | cut -d' ' -f1,4,7,9 | sort | uniq -c | sort -rn | head
```

## 2. Filesystem checks

Mandiant's guidance names the artefacts directly [6]:

* `.jsp` files under
  `.../webserv/<domain>/applications/peoplesoft/PSEMHUB.war/` that are not
  part of the shipped product — that is a web shell;
* unexpected files under the PIA web tier generally, including
  `[victim_abbreviation]_fanout.sh`, the lateral-movement and defacement script
  used in June 2026;
* MeshCentral agent installations (see the Sigma rule in this folder).

## 3. Endpoint: the MeshCentral staging agent

In the June campaign the actor staged **customised MeshCentral agents
masquerading as legitimate cloud endpoints** to run administrative commands
[6]. MeshCentral is a legitimate remote-management tool; its presence is not
malicious by itself, which is exactly why it is a useful staging choice.

Hunt for:

* `meshagent.exe` / `Mesh Agent` service installed on a PeopleSoft web or app
  server, especially with a parent process of `java.exe`/`w3wp.exe`;
* agent configuration pointing at a host that is not your management server;
* outbound connections from the app tier to hosting providers shortly after a
  `/PSEMHUB/` POST.

## 4. Remediation is not a WAF rule

Mandiant's list, in their order [6][7]:

1. Patch CVE-2026-35273 (Oracle Security Alert). WAF rules are not a substitute.
2. Disable the Environment Management Hub service (multi-server) or remove the
   `PSEMHUB` application (single-server) where the patch cannot be applied
   immediately.
3. If neither is possible, block `/PSEMHUB/*` and
   `/PSIGW/HttpListeningConnector` at the perimeter — and remember the
   encoded-path trick means a string rule may not survive a motivated attacker.
4. Search the web tier for unexpected `.jsp` files and the `fanout.sh` script.
5. Review PIA logs for the POSTs above, including encoded variants.

## Detection-engineering exercise

Take the September bypass and ask: what class of rule would still catch it?

* A rule on the **decoded** path (normalise before matching) catches it.
* A rule on the **servlet mapping** (any request routed to `PSEMHUB.war`)
  catches it regardless of encoding.
* A rule on **behaviour** (POST to the app tier returning 200 with a large body,
  from an ASN never seen before) catches it and the next variant.

That progression — string → normalised string → behaviour — is the exercise.

## References

[6] Mandiant/GTIG, June 2026 PeopleSoft post (CVE-2026-35273, remediation list).
[7] Mandiant/GTIG, September 2026 update (WAF bypass, web shells).
[14] The Record, 28 Sep 2026 (independent confirmation).
