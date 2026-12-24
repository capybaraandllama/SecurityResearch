# Honeypot guide: catching NemesIIS scanners

Two designs, both in this repo:

* **Tier 1 — low-interaction sensor** ([`nemesiis_honeypot.py`](nemesiis_honeypot.py)):
  a single Python file that answers like IIS 10.0 / ASP.NET 4.0.30319, logs
  every request in full, and fakes the "you are vulnerable" marker without
  executing anything. Runs on a £4 VPS or a Raspberry Pi.
* **Tier 2 — high-interaction Windows honeypot**: the lab VM from
  [`../vm/`](../vm/) with Sysmon and IIS logs, on an isolated segment.
  Full fidelity, full risk. Use only when you can rebuild it on demand.

Why bother: the same automated check that confirms a host is vulnerable is
also the cheapest possible early warning for your own estate. Huntress
published a screenshot of exactly this — their honeypot answering
NemesIIS checks while real servers were being compromised. The check is a
single GET, so a sensor sees the whole attack even when the exploit fails.

---

## 1. What the sensor sees that IIS logs lose

| Artefact | IIS W3C log | This sensor |
|---|---|---|
| Full request line (≈600 bytes, one segment) | truncated fields, `cs-uri-stem` capped | verbatim + percent-decoded copy |
| Token the scanner expects echoed (sent in a header) | headers are not logged at all | captured |
| Payload semantics (`ExternalSource`, `Shared Sub New`) | invisible | decoded and regex-classified |
| Timing/verdict | manual | `probe` / `exploit` / `scan` / `benign` per request |

A real log line from the sensor after replaying the lab PoC (fields abridged):

```json
{"ts":"2026-12-23T08:45:50+0000","src":"127.0.0.1","method":"GET",
 "request_line":"GET /(X(A))/:%E2%80%9D,1)%E2%80%A8%23If%20P=0.../..?\\..\\.. HTTP/1.1",
 "path_decoded":"/(X(A))/:\u201d,1)\u2028#If P=0\u2028End Sub\u2028Shared Sub New...",
 "verdict":"exploit",
 "indicators":["unicode_quote_u201d","line_separator_u2028","cookieless_token",
               "winsxs_page","triple_dot_traversal","backslash_traversal",
               "vbc_pragma_breakout","stale_query_trick"],
 "user_agent":"curl/8.18.0"}
```

Note `path_decoded` is 455 characters — longer than a W3C log keeps cleanly.
That is the whole reason to run the sensor.

---

## 2. Tier 1: deploy the sensor

### 2.1 Host rules

* Throwaway VPS or an isolated VLAN, **never** a production host or an IP
  that shares a domain with real services.
* **Egress filtering is mandatory.** A host that looks vulnerable attracts
  follow-on exploitation, and a wormed sensor must not become a hop. Allow
  outbound only to your log collector (or nothing at all).
* Keep no data on the box. Rebuild from an image; treat every file on it as
  hostile.

### 2.2 Run it

```bash
# bind 80 without root: grant the capability, don't run as root
sudo setcap 'cap_net_bind_service=+ep' "$(readlink -f "$(which python3)")"
useradd -r -s /usr/sbin/nologin honeypot || true
sudo install -d -o honeypot -g honeypot /var/log/honeypot
sudo -u honeypot python3 nemesiis_honeypot.py \
     --host 0.0.0.0 --port 80 \
     --log /var/log/honeypot/nemesiis.jsonl \
     --hostname WEB01

# quick self-test from another box
curl -s http://SENSOR/ | head -5                     # looks like IIS
curl -s -o /dev/null -w '%{http_code}\n' http://SENSOR/anything.aspx   # 404
```

`systemd` unit:

```ini
[Unit]
Description=NemesIIS honeypot sensor
After=network-online.target

[Service]
User=honeypot
Group=honeypot
ExecStart=/usr/bin/python3 /opt/honeypot/nemesiis_honeypot.py \
          --port 80 --log /var/log/honeypot/nemesiis.jsonl
Restart=always
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/log/honeypot
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
```

Rotate with `logrotate` (daily, `compress`, `rotate 30`) — a busy sensor on
port 80 sees tens of thousands of generic scanner hits a day; the
`PER_IP_PER_MIN` cap in the script keeps one scanner from filling the disk.

### 2.3 What the fake response does

For a probe that carries `NEMESIIS-RCE:` plus a header name, the sensor
answers `NEMESIIS-RCE:<that header's value>:WEB01` — the exact shape a
vulnerable server returns — without compiling or executing anything. Design
trade-off worth arguing about in class: this **maximises engagement** (the
scanner marks the host vulnerable and returns, often with the real exploit)
and **maximises your exposure** (you are now on a target list). The
mitigation is the isolation in §2.1, not a duller response.

If you prefer a passive sensor, run with `--hostname` set to a name that
matches your fake inventory and return 500 on probes — you keep the log
record and lose the follow-up traffic.

---

## 3. Tier 2: high-interaction Windows honeypot

Build the VM exactly as in [`../LAB-GUIDE.md`](../LAB-GUIDE.md), then:

1. **Snapshot the clean, vulnerable state.** You will need it: a successful
   high-interaction compromise usually ends in a miner, a webshell, or
   ransomware (Huntress saw `.sorry` ransomware on Server 2012 R2 within
   days). Roll back per engagement, not per week.
2. **Add Sysmon** with a config that keeps process creation with command
   lines (event 1), network connections (3), file creation (11) and DNS (22).
   The interesting chain is `w3wp.exe → vbc.exe → cmd.exe`.
3. **Full IIS logging**: add `cs-uri-query`, `cs(User-Agent)`, `cs(Referer)`,
   `time-taken`; keep the default `W3SVC1` log. Copy them out hourly — the
   attacker's first move is often to clear logs.
4. **Network**: reachable only from a controlled jump host; outbound blocked
   except to a sinkhole you control, so you can see what the payload tries to
   download without letting it succeed.
5. **Never** reuse credentials, machine keys or domain membership from
   anything real.

What you get that Tier 1 cannot: the actual follow-on payload, the exact
command lines, the webshell dropped into `wwwroot`, and the machine-key
theft attempt. That is what makes the detection rules in
[`../detection/`](../detection/) testable.

---

## 4. Analysing what you collect

Minimum useful metrics per day:

```bash
# volume and verdict split
jq -r '.verdict' /var/log/honeypot/nemesiis.jsonl | sort | uniq -c

# top sources
jq -r '.src' /var/log/honeypot/nemesiis.jsonl | sort | uniq -c | sort -rn | head

# tooling fingerprint
jq -r 'select(.verdict!="benign") | .user_agent' /var/log/honeypot/nemesiis.jsonl \
  | sort | uniq -c | sort -rn | head

# probe vs exploit in the same minute from the same IP
jq -r 'select(.verdict!="benign") | "\(.ts[0:16]) \(.src) \(.verdict)"' \
  /var/log/honeypot/nemesiis.jsonl | sort | uniq -c | sort -rn | head
```

Useful questions for a write-up:

* How long between the first `probe` and the first `exploit` from the same
  source? (Automated frameworks: minutes. Hands-on: hours.)
* Do scanners reuse one token across targets? Extract the header value from
  `request_line` and count. Reuse fingerprints a campaign.
* Which WinSxS directory names do scanners try, and in what order? That tells
  you which build they assume, which is a decent proxy for their target list.
* What fraction of probes are followed by an exploit at all? A low ratio
  suggests a scan-only botnet; a high ratio suggests a focused campaign.

---

## 5. Legal and ethical notes (read before deploying)

* **Jurisdiction.** Running a honeypot is legal in most places; *enticing*
  someone into it, retaining their data, or retaliating is where the lines
  are. In the EU, captured IPs are personal data — define a retention period,
  a lawful basis and an access list before you collect.
* **No counter-attack, no active response, no "hack back".** The sensor logs
  and answers; that is all.
* **Don't fake a brand you don't own.** The default page here imitates a
  generic IIS welcome page, which is a normal part of running a web server.
  Impersonating a third party's login page is a different argument.
* **Disclose responsibly.** If you capture a payload, share hashes with the
  vendors whose rules you rely on (Talos, Huntress, Microsoft) rather than
  publishing live infrastructure.
* **The sensor is a target.** Assume it will be compromised eventually and
  design so that this is boring: no secrets, no shared network, rebuildable.

---

## 6. Validation performed in this repo

| Check | Command | Result |
|---|---|---|
| Benign page | `curl -s http://127.0.0.1:8081/` | 200, IIS-style HTML |
| Unknown path | `curl -o /dev/null -w '%{http_code}' http://127.0.0.1:8081/nope.aspx` | 404 |
| Real exploit shape (stock variant) | replay `lab_poc.py --dry-run` path with `curl --path-as-is` | 200, `NEMESIIS-LAB:…:WEB01`, JSONL verdict `exploit`, 8 indicators |
| Header fidelity | response headers | single `Server: Microsoft-IIS/10.0`, `X-Powered-By: ASP.NET`, `X-AspNet-Version: 4.0.30319` |
| Log fidelity | `jq .path_decoded` | full 455-char injected path retained |

The sensor has not been exposed to the internet; the traffic above is the
lab PoC replayed locally, which is the same byte sequence scanners send.
