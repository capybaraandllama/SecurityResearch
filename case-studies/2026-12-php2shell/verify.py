#!/usr/bin/env python3
"""Package check for this case study.

  ./verify.py

Checks, and exits non-zero on any failure:
  1. every inline [n] in README.md has a reference, and every reference is used
  2. every relative markdown link resolves on disk
  3. sources/index.csv lists every archived file, with a matching sha256
  4. the source zip opens and its entries match the directory
  5. every lab script passes its own self-test or validator

It does not check prose, and it does not replace `suricata -T`.
"""

import csv
import hashlib
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def md_files():
    for root, _, files in os.walk(HERE):
        if "_raw" in root:
            continue
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(root, f)


def check_citations():
    readme = open(os.path.join(HERE, "README.md")).read()
    body, _, refs = readme.partition("## 12. References")
    used = {int(n) for n in re.findall(r"\[(\d+)\]", body)}
    defined = {int(n) for n in re.findall(r"^(\d+)\. ", refs, re.M)}
    problems = []
    missing = sorted(used - defined)
    unused = sorted(defined - used)
    if missing:
        problems.append(f"cited but not defined: {missing}")
    if unused:
        problems.append(f"defined but never cited: {unused}")
    if sorted(defined) != list(range(1, max(defined) + 1)):
        problems.append("reference numbering has gaps")
    return problems


def check_links():
    problems = []
    for path in md_files():
        text = open(path).read()
        for target in re.findall(r"\]\(([^)#]+?)(?:#[^)]*)?\)", text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if not os.path.exists(resolved):
                problems.append(f"{os.path.relpath(path, HERE)} -> {target}")
    return problems


def check_index_and_zip():
    src = os.path.join(HERE, "sources")
    problems = []
    rows = list(csv.DictReader(open(os.path.join(src, "index.csv"))))
    listed = {r["file"] for r in rows}
    on_disk = {f for f in os.listdir(src)
               if f.endswith(".md") and f != "NOTICE.md"}
    if listed != on_disk:
        problems.append(f"index/disk mismatch: only-index {sorted(listed - on_disk)}, "
                        f"only-disk {sorted(on_disk - listed)}")
    for r in rows:
        data = open(os.path.join(src, r["file"]), "rb").read()
        if hashlib.sha256(data).hexdigest() != r["sha256"]:
            problems.append(f"sha256 mismatch for {r['file']}")
    zips = [f for f in os.listdir(src) if f.endswith(".zip")]
    if len(zips) != 1:
        problems.append(f"expected one zip, found {zips}")
        return problems
    z = zipfile.ZipFile(os.path.join(src, zips[0]))
    if z.testzip() is not None:
        problems.append("zip is corrupt")
    entries = {os.path.basename(n) for n in z.namelist()}
    missing = (on_disk | {"index.csv", "NOTICE.md"}) - entries
    if missing:
        problems.append(f"zip missing {sorted(missing)}")
    return problems


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def check_scripts():
    problems = []
    checks = [
        (["poc/oom_trigger.py", "--selftest"], os.path.join(HERE, "lab")),
        (["detection/triage_php2shell.py", "--selftest"], os.path.join(HERE, "lab")),
        (["detection/validate_detections.py"], os.path.join(HERE, "lab")),
    ]
    for args, cwd in checks:
        rc, out = run([PY] + args, cwd)
        label = " ".join(args)
        if rc != 0:
            problems.append(f"{label} failed:\n{out}")
        else:
            print(f"  ok  {label}: {out.splitlines()[0] if out else 'pass'}")
    return problems


def main():
    failures = 0
    for name, fn in (("citations", check_citations),
                     ("relative links", check_links),
                     ("sources index + zip", check_index_and_zip)):
        probs = fn()
        print(("FAIL " if probs else "ok   ") + name)
        for p in probs:
            print("     -", p)
        failures += bool(probs)
    print("scripts")
    probs = check_scripts()
    for p in probs:
        print("     -", p)
    failures += bool(probs)
    print(f"\n{'FAILED' if failures else 'package OK'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
