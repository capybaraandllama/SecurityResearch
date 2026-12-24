# Hunting queries — PHP2Shell

Fields and index names differ per platform; these are written against the
field names in the sample logs and should be mapped before use. The signals
come from the sources in `../../references.md`, principally Datadog [8] and
the CISA alert [11].

## 1. Fatal during request startup (the strongest single log signal)

Splunk:

```
index=web sourcetype=apache:error "Allowed memory size of" "in Unknown on line 0"
| rex "Allowed memory size of (?<limit>\d+) bytes exhausted \(tried to allocate (?<want>\d+)"
| stats count min(_time) as first max(_time) as last by host, limit, want
| where count >= 2
```

Elastic (EQL):

```
sequence by host.hostname with maxspan=2m
  [ any where process.name in ("httpd","apache2") and message like "*Allowed memory size of*" and message like "*Unknown on line 0*" ]
  [ any where process.name in ("httpd","apache2") and message like "*Segmentation fault*" ]
```

KQL (Sentinel / Defender XDR, custom table):

```
WebServerLogs
| where Message has "Allowed memory size of" and Message has "Unknown on line 0"
| summarize fatals=count(), firstSeen=min(TimeGenerated), lastSeen=max(TimeGenerated) by Host, bin(TimeGenerated, 5m)
| where fatals >= 2
```

A single fatal is noise (large legitimate uploads hit it too). A burst, or a
fatal followed by a worker crash, is not [8].

## 2. Worker crash without a PHP fatal

```
index=web sourcetype=apache:error "AH00052" "exit signal Segmentation fault"
| stats count by host, bin(_time, 1m)
| where count >= 2
```

Datadog's refined exploit returns 200 and leaves the worker alive, so absence
of this signal means nothing; presence of it is a failed guess, i.e. an
attacker was probably close [8].

## 3. Oversized session cookie in a response

A `Set-Cookie` carrying a long percent-encoded or binary-looking `PHPSESSID`
is the memory-disclosure stage [7][8]. In a proxy/WAF log:

```
index=proxy
| where match(set_cookie, "PHPSESSID=[^;]{64,}")
| eval suspicious=if(match(set_cookie, "%[0-9A-Fa-f]{2}"), "encoded-bytes", "long-id")
```

## 4. Request shape (WAF or reverse-proxy logs)

```
index=waf method=POST
| where match(content_type, "multipart/form-data")
| eval parts=mvcount(split(body, "Content-Disposition"))
| where parts > 100 OR len(body) > 2000000 OR isNull(user_agent)
| table _time, src_ip, uri, parts, len(body), user_agent
```

The published tooling sends no User-Agent, uses a ten-character boundary and
adds five numbered `q...=v` parameters to the memory-pressure request [15].

## 5. Process follow-through

```
index=endpoint sourcetype=process
| where parent_process_name in ("httpd","apache2","php-fpm","php-fpm8.4")
| where process_name in ("sh","bash","dash","curl","wget","nc","python3")
| table _time, host, parent_process_name, process_name, process
```

Baseline first: plenty of applications shell out from a request. The signal
is a shell from a worker that has no business spawning one, especially right
after a burst of startup fatals [8].

## 6. What not to hunt on

- `POST /` — every site has a front page.
- A 500 response — both builds return 500 for several shapes; the fixed build
  even returns 200 for one that the vulnerable build dies on.
- The presence of `PHP_SESSION_UPLOAD_PROGRESS` alone — PHP documents the
  field, and session.trans_sid can add session IDs to ordinary forms [8].
