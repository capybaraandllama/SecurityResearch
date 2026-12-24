#!/usr/bin/env python3
"""Structural validation for the detection pack.

This is not a substitute for the real validators. It checks what can be
checked without the products installed:

  * every Sigma file parses as YAML, has a UUID `id`, a `title`, a `logsource`,
    exactly one `condition` at the detection level, and no dangling
    `|re`/`|contains` modifier on a missing field
  * every Suricata rule is a single logical line, has balanced parentheses and
    quotes, the required keywords (msg, flow, sid, rev, classtype), a unique
    sid, and a pcre block with exactly two delimiters

Run:  ./validate_detections.py            (exit 1 on any failure)
"""

import glob
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED_SIGMA = ("title", "id", "logsource", "detection", "level")


def check_sigma(path):
    problems = []
    try:
        import yaml
    except ImportError:
        problems.append("pyyaml not installed; cannot parse")
        return problems
    try:
        doc = yaml.safe_load(open(path))
    except Exception as e:
        return [f"YAML parse error: {e}"]
    for k in REQUIRED_SIGMA:
        if k not in doc:
            problems.append(f"missing key {k!r}")
    try:
        uuid.UUID(str(doc.get("id", "")))
    except ValueError:
        problems.append("id is not a UUID")
    det = doc.get("detection") or {}
    conds = [k for k in det if k == "condition"]
    if len(conds) != 1:
        problems.append(f"expected one condition at detection level, found {len(conds)}")
    if "condition" in det and not isinstance(det["condition"], str):
        problems.append("condition is not a string")
    if "timeframe" in det:
        problems.append("timeframe must live under detection, not inside condition "
                        "(harmless here, but pipelines differ)")
    for name, sel in det.items():
        if name in ("condition", "timeframe"):
            continue
        if not isinstance(sel, dict):
            problems.append(f"selection {name!r} is not a mapping")
            continue
        for field in sel:
            base = field.split("|")[0]
            if not base:
                problems.append(f"selection {name!r} has an empty field name")
    return problems


def split_rule(line):
    """Split a Suricata rule into header and option list, respecting quotes."""
    in_q = False
    esc = False
    depth = 0
    start = line.index("(")
    opts, cur = [], []
    for ch in line[start + 1:]:
        if esc:
            cur.append(ch)
            esc = False
            continue
        if ch == "\\" and in_q:
            cur.append(ch)
            esc = True
            continue
        if ch == '"':
            in_q = not in_q
            cur.append(ch)
            continue
        if not in_q and ch == ";":
            opts.append("".join(cur).strip())
            cur = []
            continue
        if not in_q and ch == "(":
            depth += 1
        if not in_q and ch == ")":
            if depth == 0:
                opts.append("".join(cur).strip())
                return line[:start], [o for o in opts if o]
            depth -= 1
        cur.append(ch)
    return line[:start], None


def check_suricata(path):
    problems = []
    sids = {}
    for n, raw in enumerate(open(path), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "(" not in line or not line.endswith(")"):
            problems.append(f"line {n}: not a single complete rule")
            continue
        header, opts = split_rule(line)
        if opts is None:
            problems.append(f"line {n}: unbalanced parentheses")
            continue
        if not re.match(r"^(alert|drop|pass|reject) \w+ \S+ \S+ -> ", header):
            problems.append(f"line {n}: bad rule header {header!r}")
        keys = [o.split(":", 1)[0].strip() for o in opts if ":" in o]
        for need in ("msg", "flow", "sid", "rev", "classtype"):
            if need not in keys:
                problems.append(f"line {n}: missing {need}")
        for o in opts:
            if o.startswith("pcre:"):
                body = o[5:].strip()
                if not (body.startswith('"/') and body.endswith('/"')):
                    problems.append(f"line {n}: pcre not delimited by /.../")
                if body.count("/") < 2:
                    problems.append(f"line {n}: pcre missing delimiters")
            if o.startswith("content:"):
                if not (o[8:].startswith('"') and o.rstrip().endswith('"')):
                    problems.append(f"line {n}: content value not quoted")
        m = re.search(r"sid:\s*(\d+)", line)
        if m:
            if m.group(1) in sids:
                problems.append(f"line {n}: duplicate sid {m.group(1)} "
                                f"(also line {sids[m.group(1)]})")
            sids[m.group(1)] = n
    return problems


def main():
    sigma = sorted(glob.glob(os.path.join(HERE, "*.yml")))
    rules = sorted(glob.glob(os.path.join(HERE, "*.rules")))
    failed = 0
    for p in sigma:
        probs = check_sigma(p)
        print(("FAIL " if probs else "ok   ") + os.path.basename(p))
        for x in probs:
            print("     -", x)
        failed += bool(probs)
    for p in rules:
        probs = check_suricata(p)
        print(("FAIL " if probs else "ok   ") + os.path.basename(p))
        for x in probs:
            print("     -", x)
        failed += bool(probs)
    print(f"\n{len(sigma)} sigma file(s), {len(rules)} rules file(s), {failed} failing")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
