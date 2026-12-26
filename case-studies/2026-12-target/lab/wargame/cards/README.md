# Printable card decks

Three decks, generated from the CSVs one directory up so that the cards can
never drift from the adjudication tables. Do not edit the HTML; edit the CSV
and re-run the builder.

| Deck | File | Cards | Who holds it |
|---|---|---|---|
| Red — capability | `red-deck.pdf` | 12 | Red cell |
| Blue — action | `blue-actions.pdf` | 11 | Blue cell |
| White — alerts | `blue-alerts.pdf` | 12 | **White only** |

## Printing

A4, portrait, 6 mm margins, three by three per sheet: **nine 63.5 × 88.9 mm
(poker-size) cards per page**. Every deck is two pages. Print at 100% — "fit to
page" shrinks the cards out of poker size and they stop shuffling well.

**Cut on the card border.** The border is the cut line; there are no separate
crop marks because a 3 mm gutter is not wide enough for marks that do not
print on the neighbour.

**Put each deck on its own colour of paper** — red stock, blue stock, amber or
cream stock. That is cheaper than duplexing backs and it still means a card
face-down on the table is obviously a Red card, a Blue action or an alert.
If you only have white, print the deck name from the top band and fold a strip
of tape down the back instead.

**One set per table.** The cells share a hand; 6–10 participants do not need
one card each. A second copy of the alert deck is genuinely useful, because
White reads those aloud and passes them across.

The alert deck prints *without* any marker of which alerts are material and
which are noise — that judgement is the game. `../blue-alerts.csv` and
`ORGANIZER-ANSWER-KEY.md` hold the truth, and they stay with White.

## Regenerating

    ./build-cards.py          # rewrites the three .html files
    ./build-cards.py --pdf    # also renders .pdf through headless Chromium

The builder reads `../red-cards.csv`, `../blue-actions.csv` and
`../blue-alerts.csv`. The red deck's risk bands come from the `risk` column,
which the participant pack's table also uses; if you change a card's cost or
prerequisite, that is the file to change.

## Why the cards exist

The game is played against a clock with two closed hands. A sheet of paper with
a list on it invites reading ahead and negotiating over the list; a dealt hand
enforces the constraint the game is about — you can only do what you can pay
for, and you do not know what is coming. The physical form is doing work, not
decoration.
