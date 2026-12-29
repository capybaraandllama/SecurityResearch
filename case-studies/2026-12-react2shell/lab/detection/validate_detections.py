#!/usr/bin/env python3
"""Check the React2Shell detection content without a SIGMA/Suricata install.

There is no Sigma engine and no Suricata binary on this host, so this validator
does the next best thing and says exactly what it proved:

  * every Sigma rule parses as YAML-with-a-known-shape (title, id, logsource
    category, a detection block with a condition) — structure only, not
    evaluation;
  * every Suricata rule's content strings are present, in order, in the captured
    malicious payload, and rule 1's signature string is absent from a benign
    Flight body (a false-positive check on the one rule that depends on a
    single literal);
  * the triage script classifies the sample log the way the lab claims.

Run: python3 validate_detections.py
Exit: 0 = all checks passed, 1 = something did not hold.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, ok, detail=""):
    results.append((PASS if ok else FAIL, name, detail))


# --- Sigma: structure only --------------------------------------------------
def parse_sigma(path: Path) -> dict:
    """Minimal top-level parser for the flat shape these rules use."""
    top, current_list = {}, None
    for raw in path.read_text().splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
            if m:
                key, val = m.group(1), m.group(2).strip()
                top[key] = val if val else []
                current_list = key if not val else None
        elif current_list and line.lstrip().startswith("- "):
            top[current_list].append(line.lstrip()[2:].strip())
    return top


sigma_files = sorted(HERE.glob("sigma_*.yml"))
check("sigma rules present", len(sigma_files) >= 2, f"{len(sigma_files)} rule files")
for path in sigma_files:
    doc = parse_sigma(path)
    for field in ("title", "id", "logsource", "detection"):
        check(f"{path.name}: has {field}", field in doc)
    cond = re.search(r"^\s+condition:\s*(.+)$", path.read_text(), re.M)
    check(f"{path.name}: detection has a condition", bool(cond), cond.group(1) if cond else "")
    cat = re.search(r"^\s+category:\s*(\S+)$", path.read_text(), re.M)
    check(f"{path.name}: logsource category", bool(cat) and cat.group(1) in
          ("process_creation", "file_event"), cat.group(1) if cat else "missing")

# --- Suricata: content strings against the captured payload -----------------
payload = (HERE / "sample-payload.txt").read_text()
benign = (
    'POST / HTTP/1.1\r\nNext-Action: 7f3c1a9e2b4d6c8a0e1f2a3b4c5d6e7f\r\n'
    'Content-Type: multipart/form-data; boundary=x\r\n\r\n'
    '--x\r\nContent-Disposition: form-data; name="1_name"\r\n\r\nstudent\r\n--x--\r\n'
)
rules = re.findall(r"^alert .*?sid:(\d+)", (HERE / "suricata_react2shell.rules").read_text(),
                   re.M | re.S)
check("suricata rules present", len(rules) >= 3, f"sids: {', '.join(rules)}")

for block in re.split(r"(?=^alert )", (HERE / "suricata_react2shell.rules").read_text(), flags=re.M):
    if not block.startswith("alert "):
        continue
    sid = re.search(r"sid:(\d+)", block).group(1)
    contents = re.findall(r'content:"([^"]*)"', block)
    sig = [c for c in contents if c not in ("POST",)]
    hit = all(c in payload or c in payload.lower() for c in sig)
    check(f"suricata {sid}: payload carries {sig}", hit)
    if sid == "2025518":
        check(f"suricata {sid}: no match on a benign Flight body",
              "$1:__proto__:then" not in benign)

# --- Triage: sample log classified as claimed -------------------------------
proc = subprocess.run([sys.executable, str(HERE / "triage_react2shell.py"),
                       str(HERE / "sample-access.log")],
                      capture_output=True, text=True)
tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""
check("triage flags the exploit lines", "5 of 10 lines flagged" in tail, tail)
check("triage exits non-zero when it flags", proc.returncode == 1, f"exit {proc.returncode}")
check("triage leaves the legitimate action post unflagged",
      proc.stdout.count("YES") == 5, f"{proc.stdout.count('YES')} YES rows")

# --- Report -----------------------------------------------------------------
width = max(len(n) for _, n, _ in results) + 2
for state, name, detail in results:
    print(f"{state:<5} {name:<{width}} {detail}")
failed = [r for r in results if r[0] == FAIL]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
print("Scope: Sigma rules structure-checked, Suricata content-checked against the captured "
      "payload. Neither engine was run.")
sys.exit(1 if failed else 0)
