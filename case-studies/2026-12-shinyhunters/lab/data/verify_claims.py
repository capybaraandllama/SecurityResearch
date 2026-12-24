#!/usr/bin/env python3
"""
verify_claims.py - check breach claims against confirmed figures
=================================================================

ShinyHunters' public numbers are a pressure tactic. The FBI says the group
exaggerates access and sometimes invents compromising material [8]; Sekoia
documents repeated claim-versus-confirmation gaps [3]. This script turns that
observation into an exercise: every claim gets a status, a ratio where both
numbers exist, and a plausibility flag where a victim population is known.

Usage
-----
    python3 verify_claims.py claims_vs_confirmed.csv
    python3 verify_claims.py --json out.json claims_vs_confirmed.csv
    python3 verify_claims.py --selftest

Status values
-------------
    confirmed    both figures present and within 20% of each other
    inflated     both present, claim exceeds confirmation by >20%
    unverified   claim present, no confirmed figure
    understated  confirmation exceeds the claim by >20% (rare; kept for honesty)

The script deliberately does not decide whether a claim is *false*: a victim
may simply not have published a number. "Unverified" is the honest label.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys

FIELDS = ["victim", "year", "claimed_records", "confirmed_records",
          "claimed_basis", "confirmation_basis", "victim_population",
          "source_ref", "note"]

INFLATION = 1.20


def num(value: str) -> int | None:
    """Parse '1,000,000', ' 275000000 ', '' or 'unknown' into an int or None."""
    if value is None:
        return None
    s = str(value).strip().replace(",", "").replace("_", "")
    if not s or s.lower() in {"unknown", "n/a", "na", "-", "none"}:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def classify(claimed: int | None, confirmed: int | None) -> str:
    if claimed is None and confirmed is None:
        return "no-figure"
    if claimed is None:
        return "confirmed-only"
    if confirmed is None:
        return "unverified"
    ratio = claimed / confirmed if confirmed else float("inf")
    if ratio > INFLATION:
        return "inflated"
    if ratio < 1 / INFLATION:
        return "understated"
    return "confirmed"


def load(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [f for f in FIELDS if f not in reader.fieldnames]
        if missing:
            raise SystemExit(f"missing columns: {missing}")
        rows = []
        for raw in reader:
            row = {k: (raw.get(k) or "").strip() for k in FIELDS}
            claimed = num(row["claimed_records"])
            confirmed = num(row["confirmed_records"])
            population = num(row["victim_population"])
            row.update({
                "claimed": claimed,
                "confirmed": confirmed,
                "population": population,
                "status": classify(claimed, confirmed),
                "ratio": (claimed / confirmed) if (claimed and confirmed) else None,
                "plausibility": (
                    "exceeds_population" if (claimed and population and claimed > population)
                    else ("plausible" if (claimed and population) else "unknown")
                ),
            })
            rows.append(row)
    return rows


def summarise(rows: list[dict]) -> dict:
    claimed_total = sum(r["claimed"] or 0 for r in rows)
    unverified_total = sum(r["claimed"] or 0 for r in rows if r["status"] == "unverified")
    ratios = [r["ratio"] for r in rows if r["ratio"]]
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {
        "rows": len(rows),
        "status_counts": counts,
        "claimed_records_total": claimed_total,
        "unverified_claimed_records": unverified_total,
        "unverified_share_of_claimed": round(unverified_total / claimed_total, 3) if claimed_total else None,
        "ratio_sample_size": len(ratios),
        "median_inflation_ratio": round(statistics.median(ratios), 2) if ratios else None,
        "max_inflation_ratio": round(max(ratios), 2) if ratios else None,
    }


def render(rows: list[dict]) -> None:
    order = {"inflated": 0, "unverified": 1, "confirmed": 2, "understated": 3,
             "confirmed-only": 4, "no-figure": 5}
    rows = sorted(rows, key=lambda r: (order.get(r["status"], 9), -(r["claimed"] or 0)))
    print(f"{'victim':30} {'year':5} {'claimed':>14} {'confirmed':>14} {'status':11} {'ratio':>7}  plausibility")
    for r in rows:
        c = f"{r['claimed']:,}" if r["claimed"] else "-"
        k = f"{r['confirmed']:,}" if r["confirmed"] else "-"
        ratio = f"{r['ratio']:.1f}x" if r["ratio"] else "-"
        plaus = "-" if r["plausibility"] == "unknown" else r["plausibility"]
        print(f"{r['victim'][:30]:30} {r['year']:5} {c:>14} {k:>14} {r['status']:11} {ratio:>7}  {plaus}")
    s = summarise(rows)
    print()
    print(f"rows: {s['rows']}  status: {s['status_counts']}")
    if s["unverified_share_of_claimed"] is not None:
        print(f"claimed records that are unverified: {s['unverified_share_of_claimed']:.0%} "
              f"({s['unverified_claimed_records']:,} of {s['claimed_records_total']:,})")
    if s["median_inflation_ratio"]:
        print(f"inflation where both numbers exist (n={s['ratio_sample_size']}): "
              f"median {s['median_inflation_ratio']}x, max {s['max_inflation_ratio']}x")
        if s["ratio_sample_size"] < 5:
            print("  note: with a handful of paired figures the median is unstable - one outlier "
                  "and one exact match is not a trend")
    print("\nReminder: 'unverified' means the victim published no figure, not that the claim is false.")


def selftest() -> int:
    """Assertions on the shipped dataset, so a broken parser fails loudly."""
    rows = load(__file__.rsplit("/", 1)[0] + "/claims_vs_confirmed.csv")
    by = {r["victim"]: r for r in rows}

    assert by["AT&T"]["status"] == "confirmed"
    assert by["Pizza Hut Australia"]["status"] == "inflated"
    assert by["Ticketmaster (Live Nation)"]["status"] == "unverified"
    assert by["Qantas"]["status"] == "confirmed-only"

    pizza = by["Pizza Hut Australia"]
    assert 150 < pizza["ratio"] < 160, pizza["ratio"]          # 30,000,000 / 193,000

    s = summarise(rows)
    assert s["rows"] == 8
    assert s["unverified_share_of_claimed"] > 0.5
    assert num("1,234,567") == 1234567
    assert num("") is None and num("unknown") is None
    print("selftest: 8 assertions passed")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path", nargs="?", default="claims_vs_confirmed.csv")
    ap.add_argument("--json", help="write the analysed rows to this file")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    rows = load(args.csv_path)
    render(rows)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"rows": rows, "summary": summarise(rows)}, fh, indent=2)
        print(f"\njson written to {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
