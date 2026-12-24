# Claim verification exercise

ShinyHunters' public numbers are part of the attack. The FBI warns that the
group exaggerates access and sometimes invents compromising material [8], and
Sekoia records repeated gaps between claims and what victims later confirmed
[3]. This folder turns that into a small quantitative exercise.

## Files

| File | What it is |
|---|---|
| `claims_vs_confirmed.csv` | 8 rows: victim, year, claimed figure, confirmed figure, the basis for each, source ref |
| `verify_claims.py` | Analyses the CSV: status per claim, ratio where both numbers exist, aggregate share of unverified records |

## Run it

```bash
python3 verify_claims.py --selftest                 # 8 assertions on the shipped data
python3 verify_claims.py claims_vs_confirmed.csv
python3 verify_claims.py --json out.json claims_vs_confirmed.csv
```

Expected output (trimmed):

```
victim                         year         claimed      confirmed status        ratio
Pizza Hut Australia            2023      30,000,000        193,000 inflated     155.4x
Salesforce campaign total      2025   1,000,000,000              - unverified        -
Ticketmaster (Live Nation)     2024     560,000,000              - unverified        -
...
rows: 8  status: {'inflated': 1, 'unverified': 3, 'confirmed': 2, 'confirmed-only': 2}
claimed records that are unverified: 79% (1,590,000,000 of 2,005,000,000)
inflation where both numbers exist (n=3): median 1.0x, max 155.44x
```

## What the numbers actually mean

* **"Unverified" is not "false."** A victim that never published a count has
  not disproved the claim; it has declined to feed it. The script refuses to
  call a claim false, because that would be its own kind of overreach.
* **Units drift.** Pizza Hut's 30M is *order records*; the 193,000 is
  *customers*. The 155x ratio is therefore indicative, not a precise
  exaggeration factor. The CSV `note` column carries this caveat and the
  exercise asks students to decide whether the ratio should exist at all.
* **The median is a trap.** With n=3 (two exact matches and one 155x outlier)
  the median is 1.0x. A student who reports "median inflation 1.0x, so claims
  are accurate" has been fooled by a small sample. The script prints the sample
  size and a warning for this reason.
* **Aggregate share is the useful number.** 79% of the claimed record volume
  in this small set has no public confirmation. That is the figure a board
  should see before repeating a headline.

## Exercise

1. Add two victims from the archived sources (`../../sources/`) that are not
   already in the CSV, with a source reference for each number. Re-run and
   explain how the aggregate moves.
2. Fill `victim_population` where a credible figure exists, and decide what a
   claim larger than the population means. (Careful: "records" and "people"
   are different units — say so in your answer.)
3. Change the inflation threshold from 1.2 to 1.5 and then to 3.0. Which rows
   change status, and what does that tell you about threshold-driven
   classification of an adversary's claims?
4. Write the one-sentence caveat you would put in a press release that has to
   mention a claimed record count, without amplifying it.

## Source refs

`source_ref` maps to the numbered references in `../../README.md` and to the
snapshots in `../../sources/`: 3 = Sekoia history; 9 = Inside Higher Ed on the
Canvas settlement. All figures were taken from those documents on 2026-12-23.
