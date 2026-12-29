# Hunting queries — React2Shell (CVE-2025-55182)

Queries for the three layers, written to be pasted into whatever the estate has.
Each one says what it finds and what it will drown you in.

## 1. Request layer

**Proxy / load balancer, header-aware (nginx with `$http_next_action` logged):**

```bash
# exploit-shaped: action POST, 500, tiny body
awk '$6=="POST" && $9 ~ /^5/ && $10 < 1024 && $NF ~ /next_action=./' access.log \
  | sort | uniq -c | sort -rn

# any Next-Action on a path that is not a real action id length (the public
# scanners send "x" or a fixed 32-hex string)
grep -E 'next_action=(x|1|[0-9a-f]{32})$' access.log | awk '{print $1, $7, $9, $NF}' | sort | uniq -c
```

**Body-aware (Suricata with `http.request_body`):** `suricata_react2shell.rules`,
sids 2025518–2025520. Rule 2025518 (`$1:__proto__:then`) is the least noisy.

**Cloud/WAF logs:** search for POST to `/` or `/_next/*` with status 500 and a
response body under 1 KB. Fastly, Cloudflare and Akamai all shipped rules on
disclosure day; check whether yours are on "log" or "block", because most were
rolled out in log mode first.

## 2. Process layer

```bash
# shell or downloader as a child of the node server
ps -eo pid,ppid,user,etimes,cmd --forest | grep -A2 -E 'node|next-server' | grep -E '\b(sh|bash|curl|wget)\b'

# the same thing after the fact, from auditd (if you have execve auditing)
ausearch -m EXECVE -ts recent | grep -E 'ppid=(parent of node)' | head
```

Sigma equivalents: `sigma_react2shell_node_shell_spawn.yml` (process_creation),
`sigma_react2shell_stager_file.yml` (file_event).

What the process layer cannot see: the in-memory payload. When the attacker uses
the Function-constructor gadget with `require('child_process').execSync()`, there
is a child process and you can see it. When they monkey-patch
`http.Server.prototype.emit` (Wiz's `/favicon.login.ico` variant), there is no
child, no file, and no log line until the backdoor is used.

## 3. File layer

```bash
# executables appearing under temp paths owned by the web user
find /tmp /var/tmp /dev/shm -maxdepth 2 -type f -executable -newermt '-2 hours' -ls 2>/dev/null

# XMRig-shaped artefacts reported in the wild
grep -rlE 'xmrig|stratum\+tcp' /tmp /var/tmp 2>/dev/null
```

## 4. Post-exploitation tells worth a separate rule

* Requests for paths the application does not serve, answered 200:
  `/favicon.login.ico` with query parameters was Wiz's magic path.
* New outbound connections from the Node process to a bare IP on a high port —
  `/proc/<pid>/net/tcp` plus `ss -tnp` and a baseline of what the app talks to.
* Cloud metadata access from the app container: `169.254.169.254` in
  `ss -tnp` or in the proxy's CONNECT log.

## Baseline numbers to calibrate against

From GreyNoise's 8 January 2026 update: 8.1M attack sessions, 8,163 source IPs
across 1,071 ASNs and 101 countries, 70k+ unique payloads, 700 JA4H and 340 JA4T
fingerprints. From Bitsight (18 December 2025): 68k requests at their honeypots,
97% exploit attempts, ~7% carrying real payloads, 42 unique exploit variants
across 60 ports (top: 3000, 3001, 3002, 80, 8080).

If your numbers are far from those, you are either logging much less than you
think or you are not exposed.
