#!/usr/bin/env python3
"""Package check for the Target 2013 case study.

  ./verify.py

Checks, and exits non-zero on any failure:
  1. every inline [n] in README.md has a reference, and every reference is used
  2. every relative markdown link in every file resolves on disk
  3. sources/index.csv lists every archived file, with a matching sha256
  4. the source zip opens and its entries match the directory
  5. every CSV parses and has a consistent column count
  6. the wargame's cross-references hold: every card and alert named in the
     organiser guide or adjudication table exists in the card/alert files

It does not check prose.
"""

import csv
import hashlib
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
import html as html_mod

HERE = os.path.dirname(os.path.abspath(__file__))
failures = []
notes = []


def fail(msg):
    failures.append(msg)


def md_files():
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in (".git",)]
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(root, f)


def check_citations():
    readme = os.path.join(HERE, "README.md")
    text = open(readme, encoding="utf-8").read()
    body, sep, refs = text.partition("## 12. References")
    if not sep:
        fail("README.md: no '## 12. References' heading")
        return
    used = {int(n) for n in re.findall(r"\[(\d+)\]", body)}
    defined = {int(n) for n in re.findall(r"^(\d+)\. ", refs, re.M)}
    for n in sorted(used - defined):
        fail(f"README.md: inline [{n}] has no reference entry")
    for n in sorted(defined - used):
        fail(f"README.md: reference {n} is never cited in the body")
    notes.append(f"citations: {len(used)} used, {len(defined)} defined")


def check_links():
    link_re = re.compile(r"\[[^\]]*\]\(([^)#][^)]*)\)")
    checked = 0
    for path in md_files():
        base = os.path.dirname(path)
        for target in link_re.findall(open(path, encoding="utf-8").read()):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            target = target.split("#")[0]
            if not target:
                continue
            checked += 1
            if not os.path.exists(os.path.join(base, target)):
                fail(f"{os.path.relpath(path, HERE)}: broken link -> {target}")
    notes.append(f"links: {checked} relative links checked")


def check_index_and_zip():
    idx = os.path.join(HERE, "sources", "index.csv")
    with open(idx, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    listed = {r["file"] for r in rows}
    on_disk = {
        f for f in os.listdir(os.path.join(HERE, "sources"))
        if f.endswith((".md", ".txt")) and f != "NOTICE.md"
    }
    for f in sorted(on_disk - listed):
        fail(f"sources/{f} is not listed in index.csv")
    for f in sorted(listed - on_disk):
        fail(f"sources/index.csv lists {f}, which is not on disk")
    for r in rows:
        p = os.path.join(HERE, "sources", r["file"])
        if not os.path.exists(p):
            continue
        digest = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if digest != r["sha256"]:
            fail(f"sources/{r['file']}: sha256 mismatch (index {r['sha256'][:12]}, file {digest[:12]})")
        if not r["url"].startswith("http"):
            fail(f"sources/{r['file']}: index.csv has no URL")
    notes.append(f"sources: {len(rows)} indexed, {len(on_disk)} on disk")

    zpath = os.path.join(HERE, "sources", "target-sources-2026-12-26.zip")
    if not os.path.exists(zpath):
        fail("sources/target-sources-2026-12-26.zip is missing")
        return
    with zipfile.ZipFile(zpath) as z:
        bad = z.testzip()
        if bad:
            fail(f"zip: corrupt entry {bad}")
        names = set(z.namelist())
    for f in sorted(on_disk | {"index.csv"}):
        if f not in names:
            fail(f"zip: {f} missing from archive")
    notes.append(f"zip: {len(names)} entries, integrity ok")


def check_csvs():
    count = 0
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in (".git",)]
        for f in files:
            if not f.endswith(".csv") or f == "index.csv":
                continue
            p = os.path.join(root, f)
            with open(p, newline="", encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            if not rows:
                fail(f"{os.path.relpath(p, HERE)}: empty CSV")
                continue
            width = len(rows[0])
            for i, r in enumerate(rows[1:], start=2):
                if r and len(r) != width:
                    fail(f"{os.path.relpath(p, HERE)}:{i}: {len(r)} columns, header has {width}")
            count += 1
    notes.append(f"csv: {count} data files parsed")


def check_wargame_xrefs():
    wg = os.path.join(HERE, "lab", "wargame")

    def col(path, name):
        with open(path, newline="", encoding="utf-8") as f:
            return {r[name] for r in csv.DictReader(f)}

    cards = col(os.path.join(wg, "red-cards.csv"), "card")
    alerts = col(os.path.join(wg, "blue-alerts.csv"), "alert")
    adj = os.path.join(wg, "adjudication.csv")

    with open(adj, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            card = r["red_card"]
            if card not in cards and card != "*":
                fail(f"adjudication.csv: unknown red card {card}")
            posture = r["blue_posture"]
            for m in re.findall(r"B-A-\d+", posture):
                if m not in alerts:
                    fail(f"adjudication.csv: unknown alert {m} in posture '{posture}'")
            if r["result"] not in {"EFFECT", "SIGNAL", "EXPOSED", "BLOCKED", "BLOCKED-PARTIAL",
                                   "DISRUPTED", "PARTIAL", "OBJECTIVE MET", "EFFECT-PARTIAL"}:
                fail(f"adjudication.csv: unexpected result word '{r['result']}'")

    for path in ("ORGANIZER-GUIDE.md", "PARTICIPANT-PACK.md", "ORGANIZER-ANSWER-KEY.md"):
        text = open(os.path.join(wg, path), encoding="utf-8").read()
        for m in set(re.findall(r"\bR0-\d+\b", text)):
            if m not in cards:
                fail(f"{path}: mentions card {m}, which is not in red-cards.csv")
        for m in set(re.findall(r"\bB-A-\d+\b", text)):
            if m not in alerts:
                fail(f"{path}: mentions alert {m}, which is not in blue-alerts.csv")
    notes.append(f"wargame: {len(cards)} cards, {len(alerts)} alerts, cross-references hold")


def check_timeline():
    p = os.path.join(HERE, "timeline.csv")
    with open(p, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    allowed = {"confirmed", "reported", "contested"}
    for i, r in enumerate(rows, start=2):
        status = r["status"].split(" (")[0].strip()
        if status not in allowed:
            fail(f"timeline.csv:{i}: status '{r['status']}' is not one of {sorted(allowed)}")
        if not r["source_ref"].strip():
            fail(f"timeline.csv:{i}: no source_ref")
        for n in r["source_ref"].split():
            if not n.isdigit() or not (1 <= int(n) <= 10):
                fail(f"timeline.csv:{i}: source_ref '{n}' is not a reference number")
    notes.append(f"timeline: {len(rows)} events, statuses and source refs ok")


def check_figures():
    """SVGs must be well-formed XML, carry a title and description, and have a
    PNG twin for slides. Hand-written SVG fails silently in a browser: a stray
    attribute and the whole figure renders blank, so parse it here."""
    import glob
    svgs = sorted(glob.glob(os.path.join(HERE, "lab", "wargame", "*.svg"))) + \
           sorted(glob.glob(os.path.join(HERE, "**", "*.svg"), recursive=True))
    seen = set()
    for svg in svgs:
        if svg in seen:
            continue
        seen.add(svg)
        rel = os.path.relpath(svg, HERE)
        try:
            root = ET.parse(svg).getroot()
        except ET.ParseError as e:
            fail(f"{rel}: not well-formed XML ({e})")
            continue
        for tag in ("title", "desc"):
            if root.find(f"{{http://www.w3.org/2000/svg}}{tag}") is None:
                fail(f"{rel}: no <{tag}> element")
        png = svg[:-4] + ".png"
        if not os.path.exists(png):
            notes.append(f"{rel}: no PNG twin (fine for print, awkward for slides)")
    notes.append(f"figures: {len(seen)} SVG parsed")


def check_cards():
    """Each printable deck must be regenerated from its CSV: same number of
    cards, every identifier present, and a PDF that is actually a PDF. Card
    decks drift silently — the HTML keeps looking fine while the game data has
    moved on — so count and match rather than eyeballing."""
    cards_dir = os.path.join(HERE, "lab", "wargame", "cards")
    decks = [("red-deck.html", "red-cards.csv", "card"),
             ("blue-actions.html", "blue-actions.csv", "action"),
             ("blue-alerts.html", "blue-alerts.csv", "alert")]
    for html_name, csv_name, id_col in decks:
        html_path = os.path.join(cards_dir, html_name)
        csv_path = os.path.join(HERE, "lab", "wargame", csv_name)
        if not os.path.exists(html_path):
            fail(f"cards/{html_name}: missing (run cards/build-cards.py)")
            continue
        html = open(html_path, encoding="utf-8").read()
        with open(csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        made = html.count('<article class="card">')
        if made != len(rows):
            fail(f"cards/{html_name}: {made} cards rendered, {len(rows)} rows in {csv_name}")
        if id_col == "action":
            for r in rows:
                if html_mod.escape(r["action"]) not in html:
                    fail(f"cards/{html_name}: action '{r['action']}' missing")
        else:
            for r in rows:
                if r[id_col] not in html:
                    fail(f"cards/{html_name}: id {r[id_col]} missing")
        pdf_path = html_path[:-5] + ".pdf"
        if not os.path.exists(pdf_path):
            fail(f"cards/{os.path.basename(pdf_path)}: missing")
        elif open(pdf_path, "rb").read(5) != b"%PDF-":
            fail(f"cards/{os.path.basename(pdf_path)}: not a PDF")
    notes.append(f"cards: {len(decks)} decks match their CSVs")


def main():
    if not os.path.exists(os.path.join(HERE, "README.md")):
        print("FAIL: run this from the case-study directory")
        return 2
    check_citations()
    check_links()
    check_index_and_zip()
    check_csvs()
    check_timeline()
    check_wargame_xrefs()
    check_figures()
    check_cards()

    for n in notes:
        print(f"  .. {n}")
    if failures:
        print(f"\nFAILED — {len(failures)} problem(s):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nPASS — package verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
