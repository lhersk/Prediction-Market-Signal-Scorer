"""
Prediction Market Signal Scorer

Usage:
    python scorer.py path/to/trades.csv [--min-trades 3]

Scores each trader by edge (are they actually right more than the market
implied?) and conviction (do they size up when they're more confident?),
and flags both thin sample sizes and crowded markets.
"""

import sys
import argparse
import pandas as pd


def compute_edge(row):
    """
    Edge = how far the trader's implied bet was from the market's stated
    probability, signed in the trader's favor if they were correct.

    If a trader enters at 0.35 probability and the event resolves TRUE,
    they got a favorable edge of (1 - 0.35) = 0.65.
    If it resolves FALSE, their edge is -(0.35) = -0.35 (they were wrong
    to be that confident against it).
    """
    p = row["entry_probability"]
    if row["resolved_correct"]:
        return 1 - p
    else:
        return -p


def score_traders(df, min_trades=3):
    df = df.copy()
    df["edge"] = df.apply(compute_edge, axis=1)

    # Conviction: position size relative to the trader's own median bet,
    # so a trader who always bets $500 isn't penalized next to a whale.
    median_size = df.groupby("trader")["position_size"].transform("median")
    df["relative_conviction"] = df["position_size"] / median_size

    summary = df.groupby("trader").agg(
        trades=("market", "count"),
        avg_edge=("edge", "mean"),
        avg_conviction=("relative_conviction", "mean"),
        total_pnl_proxy=("edge", "sum"),
    ).reset_index()

    summary["sample_flag"] = summary["trades"] < min_trades
    summary["edge_x_conviction"] = summary["avg_edge"] * summary["avg_conviction"]

    summary = summary.sort_values("edge_x_conviction", ascending=False)
    return df, summary


def flag_crowded_markets(df, crowd_threshold=0.5):
    """
    A market is 'crowded' if a large share of all trades in the dataset
    are concentrated in that single market -- meaning a leaderboard result
    tied to it says more about that one event than about trader skill.
    """
    market_counts = df["market"].value_counts(normalize=True)
    crowded = market_counts[market_counts >= crowd_threshold]
    return crowded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path")
    parser.add_argument("--min-trades", type=int, default=3,
                         help="Flag traders with fewer than this many trades")
    args = parser.parse_args()

    df = pd.read_csv(args.csv_path)
    df["resolved_correct"] = df["resolved_correct"].astype(bool)

    trades_df, summary = score_traders(df, min_trades=args.min_trades)

    print("\nTrader leaderboard (ranked by edge x conviction):\n")
    display_cols = ["trader", "trades", "avg_edge", "avg_conviction",
                     "edge_x_conviction", "sample_flag"]
    print(summary[display_cols].round(3).to_string(index=False))

    crowded = flag_crowded_markets(df)
    print("\nCrowded market check (>=50% of trades in one market):")
    if crowded.empty:
        print("  None -- trade activity is spread across markets.")
    else:
        for market, share in crowded.items():
            print(f"  '{market}' accounts for {share*100:.1f}% of all trades in this dataset")

    flagged = summary[summary["sample_flag"]]
    if not flagged.empty:
        print(f"\nNote: {len(flagged)} trader(s) flagged for a thin sample size "
              f"(fewer than {args.min_trades} trades) -- their edge score is "
              f"not yet reliable.")


if __name__ == "__main__":
    main()
