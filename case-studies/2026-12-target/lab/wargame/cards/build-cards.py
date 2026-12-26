#!/usr/bin/env python3
"""Render the wargame's card decks as print-ready HTML, from the CSVs.

    ./build-cards.py            # writes the three .html files next to this script
    ./build-cards.py --pdf      # also renders them through headless Chrome

The CSVs are the single source of truth for the game, so the cards cannot drift
from the adjudication tables. Change a card in `../red-cards.csv` and re-run;
never edit the HTML.

Card geometry: 63.5 x 88.9 mm (poker size) on A4, three by three, 3 mm gutters.
Cut on the border. Print each deck on a different colour of paper — that is
cheaper and clearer than duplexing backs.
"""

import csv
import html
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CSV_DIR = HERE.parent
FONT = "'Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

RISK_PIPS = {"none": 0, "low": 1, "moderate": 2, "elevated": 3, "high": 4}

CSS = """
@page { size: A4; margin: 6mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #fff; font-family: %(font)s; }
.sheet {
  display: grid;
  grid-template-columns: repeat(3, 63.5mm);
  grid-auto-rows: 88.9mm;
  gap: 3mm;
  page-break-after: always;
  break-after: page;
}
.sheet:last-child { page-break-after: auto; break-after: auto; }
.card {
  position: relative;
  width: 63.5mm; height: 88.9mm;
  border: 0.3mm solid %(edge)s;
  border-radius: 2.6mm;
  display: flex; flex-direction: column;
  overflow: hidden;
  break-inside: avoid;
  background: #fff;
}
.top {
  background: %(tint)s;
  padding: 2.6mm 3.4mm 2.2mm;
  display: flex; justify-content: space-between; align-items: baseline;
  font-size: 5.6pt; font-weight: 700; letter-spacing: 0.09em;
  text-transform: uppercase; color: %(kicker)s;
  flex: 0 0 auto;
}
.top .round {
  font-family: %(mono)s; font-size: 5.8pt; letter-spacing: 0.03em; text-transform: none;
  border: 0.25mm solid %(edge)s; border-radius: 1mm; padding: 0.5mm 1.4mm;
  color: %(ink)s; background: #fff;
}
.content { padding: 2.8mm 3.4mm 2.4mm; flex: 1 1 auto; position: relative; z-index: 2;
  display: flex; flex-direction: column; }
h2 {
  font-size: %(titlept)spt; line-height: 1.13; font-weight: 700;
  margin: 0 0 1.5mm; color: %(ink)s; letter-spacing: -0.006em;
}
.obj {
  font-size: 6.5pt; line-height: 1.25; color: %(accent)s; font-weight: 700;
  margin: 0 0 1.6mm;
}
.body { font-size: 7.1pt; line-height: 1.3; color: %(bodyink)s; margin: 0 0 1.4mm; }
.small { font-size: 6.2pt; line-height: 1.3; color: %(muted)s; }
.pips { display: inline-flex; gap: 1mm; vertical-align: -0.3mm; margin-left: 1mm; }
.pip { width: 2.3mm; height: 2.3mm; border-radius: 50%%; border: 0.25mm solid %(edge)s; }
.pip.on { background: %(accent)s; border-color: %(accent)s; }
.watermark {
  position: absolute; right: 2.4mm; bottom: 23mm; z-index: 1;
  font-family: %(mono)s; font-size: 58pt; font-weight: 700; line-height: 1;
  color: %(accent)s; opacity: 0.10; letter-spacing: -0.04em;
}
.bottom {
  flex: 0 0 auto;
  background: %(accent)s; color: #fff;
  padding: 2.2mm 3.4mm;
  display: flex; justify-content: space-between; align-items: center; gap: 2mm;
  font-size: 5.8pt; line-height: 1.25; letter-spacing: 0.02em;
}
.bottom .big {
  font-family: %(mono)s; font-size: 10pt; font-weight: 700; color: #fff; white-space: nowrap;
}
.bottom .big small { font-size: 5.6pt; font-weight: 600; letter-spacing: 0.06em; margin-left: 0.6mm; }
.bottom .ghostbig {
  font-family: %(mono)s; font-size: 8.6pt; font-weight: 700; color: %(accent)s;
  background: #fff; border-radius: 1.2mm; padding: 0.9mm 1.8mm; white-space: nowrap;
}
.rules { margin-top: auto; padding-top: 1.8mm; border-top: 0.2mm solid %(hair)s;
  font-size: 5.9pt; line-height: 1.28; color: %(muted)s; }
.idline { font-family: %(mono)s; font-size: 5.2pt; color: %(muted)s; letter-spacing: 0.04em; margin-top: 1.2mm; }
"""


def deck_css(accent, edge, kicker, tint):
    return CSS % dict(font=FONT, mono=MONO, accent=accent, edge=edge, kicker=kicker, tint=tint,
                      ink="#16181d", bodyink="#252a33", muted="#5c6570", hair="#d5dce6", titlept="10.8")


def page(title, css, cards, footer=""):
    sheets = [cards[i:i + 9] for i in range(0, len(cards), 9)]
    body = []
    for sh in sheets:
        body.append('<section class="sheet">')
        body.extend(sh)
        for _ in range(9 - len(sh)):
            body.append('<div></div>')
        body.append("</section>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{css}</style></head>
<body>
{''.join(body)}
{footer}
</body></html>
"""


def red_card(r):
    pips = RISK_PIPS.get(r["risk"], 0)
    dots = "".join(f'<span class="pip{" on" if i < pips else ""}"></span>' for i in range(4))
    prereq = r["prerequisite"].strip()
    pre = "no prerequisite" if prereq in ("", "none") else f"requires {prereq}"
    sig = "raises a signal" if r["signal_this_raises"] not in ("none", "") else "raises nothing"
    return f"""<article class="card">
  <div class="top"><span>Red · capability</span><span class="round">round {r['round_available']}</span></div>
  <div class="content">
    <h2>{html.escape(r['action'])}</h2>
    <p class="obj">→ {html.escape(r['objective'])}</p>
    <p class="body">{html.escape(pre)}</p>
    <p class="small">risk of notice<span class="pips">{dots}</span> {html.escape(r['risk'])}</p>
    <p class="rules">One card per operator, per round. Unspent OP carry over, up to 3.
    Red writes its intent before Blue declares.</p>
  </div>
  <div class="watermark">{r['cost_op']}</div>
  <div class="bottom">
    <span>{html.escape(r['risk'])} risk · {sig}<br>{r['card']}</span>
    <span class="big">{r['cost_op']}<small>OP</small></span>
  </div>
</article>"""


def action_card(a):
    cost = a["what_it_costs_the_business"].strip()
    business = ("no business cost" if cost.startswith("—") or cost.lower() == "nothing"
                else f"business: {html.escape(cost)}")
    return f"""<article class="card">
  <div class="top"><span>Blue · action</span><span class="round">{a['hours']} h</span></div>
  <div class="content">
    <h2>{html.escape(a['action'])}</h2>
    <p class="body">{html.escape(a['what_it_does'])}</p>
    <p class="small">{business}</p>
    <p class="rules">14 analyst-hours a round. Nothing carries over: an hour you do not
    spend is an hour you did not use.</p>
  </div>
  <div class="watermark">{a['hours']}</div>
  <div class="bottom">
    <span>{business}<br>blue deck · actions</span>
    <span class="big">{a['hours']}<small>h</small></span>
  </div>
</article>"""


def alert_card(al):
    return f"""<article class="card">
  <div class="top"><span>White · alert</span><span class="round">round {al['round']}</span></div>
  <div class="content">
    <h2>{html.escape(al['source'])}</h2>
    <p class="body">{html.escape(al['text'])}</p>
    <p class="small">triage {al['triage_hours']} h · deep dive +3 h</p>
    <p class="rules">White reads these in order at the start of the round. Blue cannot
    look ahead, and an alert nobody triaged still happened.</p>
  </div>
  <div class="watermark">{al['round']}</div>
  <div class="bottom">
    <span>read aloud at the start of round {al['round']}<br>not for participants</span>
    <span class="ghostbig">{al['alert']}</span>
  </div>
</article>"""


def read(name):
    with open(CSV_DIR / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build():
    decks = [
        ("red-deck.html", "Red deck — capability cards",
         deck_css("#a8232c", "#dcb9bc", "#8d1c24", "#fdf1f2"),
         [red_card(r) for r in read("red-cards.csv")]),
        ("blue-actions.html", "Blue deck — action cards",
         deck_css("#1f6feb", "#bcd0f2", "#1550b3", "#eff5ff"),
         [action_card(a) for a in read("blue-actions.csv")]),
        ("blue-alerts.html", "Alert deck — White only",
         deck_css("#c07d0a", "#e8d3ab", "#8a5a06", "#fdf6ea"),
         [alert_card(a) for a in read("blue-alerts.csv")]),
    ]
    written = []
    for name, title, css, cards in decks:
        out = HERE / name
        out.write_text(page(title, css, cards), encoding="utf-8")
        written.append((out, len(cards)))
        print(f"{name:20} {len(cards):2} cards, {-(-len(cards)//9)} sheet(s)")
    return written


def to_pdf(files):
    chrome = shutil.which("chromium") or str(
        pathlib.Path.home() / ".cache/ms-playwright/chromium-1260/chrome-linux64/chrome")
    for path, _ in files:
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                        "--no-pdf-header-footer", f"--print-to-pdf={path.with_suffix('.pdf')}",
                        f"file://{path}"], capture_output=True, check=False)
        print(f"{path.with_suffix('.pdf').name:22} {path.with_suffix('.pdf').stat().st_size} bytes")


if __name__ == "__main__":
    files = build()
    if "--pdf" in sys.argv:
        to_pdf(files)
