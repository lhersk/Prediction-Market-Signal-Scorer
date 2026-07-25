# Prediction Market Signal Scorer

Scores traders on a prediction market platform (e.g. Polymarket-style data)
by both **edge** (how often they're right relative to the market price) and
**conviction** (how much they size into a position), and flags leaderboard
entries that look more like survivorship bias or crowded trades than real skill.

## Why this matters

A raw leaderboard ranked by profit rewards a small number of huge, lucky
bets just as much as consistent, disciplined edge. This script separates
those two things so you can tell which traders are actually good versus
which just got lucky once.

## How it works

- `scorer.py` reads a CSV of resolved trades (trader, market, entry
  probability, position size, and whether the trade resolved correctly).
- For each trader it computes:
  - **Edge score**: average difference between the entry probability and
    the actual outcome, in the trader's favor, across all their trades
  - **Conviction score**: average position size relative to their own
    median, so it measures relative conviction, not just who has the
    most capital
  - **Sample size flag**: traders with fewer than a configurable number of
    trades are flagged as "insufficient sample" even if their edge score
    looks great
  - **Crowding flag**: if a large share of the scored traders were in the
    exact same market, that market gets flagged as crowded rather than a
    sign of individual skill

## Setup

```bash
pip install -r requirements.txt
python scorer.py sample_data/trades.csv
```

## CSV format

```
trader,market,entry_probability,position_size,resolved_correct
alice,Will X happen by Q1,0.35,500,TRUE
bob,Will X happen by Q1,0.62,1200,FALSE
```

## Files

- `scorer.py` — main scoring script
- `sample_data/trades.csv` — example input
- `requirements.txt`

## Possible extensions

- Pull live resolved-market data from a real prediction market API instead
  of a CSV
- Add a time-decay weighting so recent trades count more
- Export the scored leaderboard to a simple web table
