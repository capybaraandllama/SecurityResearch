# Lab guide — React2Shell (CVE-2025-55182)

Build a Next.js range that is vulnerable, prove it with one unauthenticated
request, then upgrade and prove the same request is refused. Then work the
detection pack over a mixed log.

Everything in §2–§4 was run on this host on 2026-12-28; the transcripts are in
`evidence/`. §5's detection checks were run; the Sigma and Suricata engines were
**not** (details in §6).

Range requirements: Node.js (tested on v26.15.1), npm, ~1 GB of disk for
`node_modules`, no Docker, no network exposure. The app listens on
`127.0.0.1:3000` only.

---

## 1. Build the vulnerable range

```bash
cd lab/range
npm install                      # next 15.5.6, react 19.1.1, react-dom 19.1.1
npx next build
npx next start -p 3000 &
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 200
```

`npm install` prints a warning that `sharp@0.34.5` had its install script
blocked by npm's allow-list. It is irrelevant here — the app has no images.

**Why this pair.** React 19.1.1 is in the affected set (19.1.0, 19.1.1 are both
listed); Next.js 15.5.6 ships that decoder. This is a *production* build: the bug
is not a dev-server artefact.

---

## 2. Exploit it

```bash
cd lab
python3 poc/react2shell_check.py --url http://127.0.0.1:3000/            # arith
python3 poc/react2shell_check.py --url http://127.0.0.1:3000/ --mode cmd # id
```

What you should see (from `evidence/vuln-next-15.5.6-react-19.1.1-transcript.txt`):

```
POST http://127.0.0.1:3000/  mode=arith
HTTP 500  68 bytes
first line: 0:{"a":"$@1","f":"","b":"xzTHdtIy_dnmkxCuQAp-t"}
VERDICT: VULNERABLE — injected code ran (found '49' in the reply)
```

and in `cmd` mode the digest carries the shell result:

```
1:E{"digest":"uid=1000(ducker) gid=1000(ducker) groups=1000(ducker),…"}
```

Read that carefully: **HTTP 500 is success.** The payload throws, and the thrown
error's `digest` is the exfiltration channel. A monitor that treats 5xx as
"attack failed" gets this exactly backwards.

The `arith` mode is the default on purpose: it proves code execution (the `49`
can only come from the server evaluating `7*7`) without touching the shell, the
filesystem or the process table. `cmd` runs one fixed command with no arguments
from the user. That is the whole point of a check-only probe — see the docstring
in `poc/react2shell_check.py`.

---

## 3. Patch it and try again

```bash
cd lab/range
# stop the server first; do not use `pkill -f "next start"`, it matches your own
# shell command line and kills the shell (learned the hard way, see §7)
kill $(ss -lntp | grep ':3000' | grep -o 'pid=[0-9]*' | cut -d= -f2)
npm install --no-audit --no-fund next@15.5.10 react@19.1.2 react-dom@19.1.2
npx next build                    # REQUIRED: the vulnerable code is in the build output
npx next start -p 3000 &
cd ..
python3 poc/react2shell_check.py --url http://127.0.0.1:3000/
```

Expected (`evidence/fixed-next-15.5.10-react-19.1.2-transcript.txt`):

```
HTTP 404  24 bytes
first line: Server action not found.
VERDICT: not executed — no '49' in the reply
```

The patched decoder resolves the action id *before* deserializing, so the payload
never reaches the gadget. Note the status is 404, not 500: "the action does not
exist" and "the payload was malformed" are different failures that students will
confuse.

**Version scope.** 15.5.10 / 19.1.2 were tested here. 15.5.7 was the first fix for
CVE-2025-55182; 15.5.8–15.5.10 also carry the December 11 follow-on fixes. Pairs
between those were not tested on this host, so do not tell students "any 15.5.7
is safe" — check `npm view react-server-dom-webpack versions` against the
advisory table.

---

## 4. What the exploit does not need

Worth demonstrating as a class exercise, all verified against this range:

* **No action id.** The `Next-Action` header value is arbitrary; the decoder runs
  before any lookup.
* **No login.** Nothing in the payload authenticates.
* **No server function of your own.** The page in this range has one form action.
  Wiz and React both state that an app with RSC and *no* server functions is
  still affected — the decoder is in the framework, not in your code.

---

## 5. Detection pack

```bash
cd lab/detection
python3 triage_react2shell.py sample-access.log      # 5 of 10 lines flagged, exit 1
python3 validate_detections.py                       # 21/21 checks passed, exit 0
```

`triage_react2shell.py` scores access-log lines; the sample log is synthetic but
its exploit lines reproduce the status and body sizes captured in `evidence/`.
`validate_detections.py` is the honest half: it checks the Sigma rules'
structure, checks the Suricata content strings against the real captured payload
and against a benign Flight body, and confirms the triage script's verdicts.

---

## 6. What was and was not run

| Step | Status |
|---|---|
| `npm install`, `next build`, `next start` on 15.5.6 | run |
| Probe, `arith` and `cmd` modes, vulnerable build | run — transcripts in `evidence/` |
| Upgrade to 15.5.10 / 19.1.2, rebuild, probe again | run — transcript in `evidence/` |
| `triage_react2shell.py` over the sample log | run |
| `validate_detections.py` | run — 21/21 |
| Sigma rules loaded into a Sigma engine | **not run** — no engine on the host; structure checked only |
| Suricata rules loaded into Suricata and fired on a pcap | **not run** — no binary on the host; content strings checked against the captured payload |
| Fileless `/favicon.login.ico` variant | **not reproduced** — would need a hand-built implant; described from Wiz, and only the *request* side is detectable in the log sample |
| Windows payloads (PowerShell, `-enc`, AMSI bypass) | **not reproduced** — no Windows host in this lab |

Students should be told which rows are "not run": the difference between a rule
that has fired and a rule that has merely been written is the whole discipline.

---

## 7. Gotchas found while building this

- **`pkill -f "next start"` kills your own shell** when the command line contains
  that string. Kill by port instead, as in §3.
- **Rebuild after every version change.** Changing `package.json` and restarting
  leaves the old server bundle in `.next/`; the exploit then "still works" on a
  patched tree and everyone concludes the patch failed.
- **`process.mainModule` is deprecated.** The published `cmd` payload depends on
  it. It resolved on Node 26.15.1 under `next start`; if a future Node removes it,
  `cmd` mode fails while `arith` mode still proves the vulnerability. That is why
  both modes exist.
- **Port 3000 is the default and the most-scanned port in the wild** (Bitsight's
  honeypot data). If you expose the range by mistake, you will have company
  within minutes; keep it on loopback.

---

## 8. Teardown

```bash
kill $(ss -lntp | grep ':3000' | grep -o 'pid=[0-9]*' | cut -d= -f2)
cd lab/range && rm -rf .next node_modules package-lock.json
```

Nothing in this lab writes outside `lab/range/`. The evidence transcripts are
the record of the run, not artefacts the range produced.
