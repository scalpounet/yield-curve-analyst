"""
main.py — Yield Curve Analyst entry point.

Usage:
    python main.py
    python main.py --save
    python main.py --save --out briefings/2026-04-25.md
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from analytics import compute_analytics
from claude_analyst import generate_commentary
from data_fetcher import fetch_all_market_data
from formatter import render_terminal, save_markdown


def parse_args():
    parser = argparse.ArgumentParser(description="Yield Curve Analyst — daily rates briefing")
    parser.add_argument("--save", action="store_true", help="Save briefing as Markdown")
    parser.add_argument("--out", type=str, default=None, help="Output path for markdown")
    return parser.parse_args()


def main():
    args = parse_args()

    print("\n── Yield Curve Analyst ──────────────────────────────────────")
    print(f"   {date.today().strftime('%A, %d %B %Y')}")
    print("─────────────────────────────────────────────────────────────\n")

    print("[1/3] Fetching market data…")
    try:
        market_data = fetch_all_market_data()
    except EnvironmentError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

    print("[2/3] Computing curve analytics…")
    analytics = compute_analytics(market_data)

    # ── Validation gate ───────────────────────────────────────────────────────
    missing = []
    for tenor in ["2Y", "10Y", "30Y"]:
        if market_data["us_treasuries"].get(tenor) is None:
            missing.append(f"US Treasury {tenor}")
    for tenor in ["5Y", "10Y"]:
        if market_data["us_breakevens"].get(tenor) is None:
            missing.append(f"US Breakeven {tenor}")

    if missing:
        print("\n❌ Aborting: the following data could not be fetched:")
        for item in missing:
            print(f"   • {item}")
        print("\nFix the data source errors above before running Claude.")
        sys.exit(1)

    print("[3/3] Generating rates commentary via Claude…\n")
    commentary = generate_commentary(analytics)

    render_terminal(analytics, commentary)

    if args.save:
        out_path = args.out or str(Path("briefings") / f"{date.today().isoformat()}.md")
        Path("briefings").mkdir(exist_ok=True)
        save_markdown(analytics, commentary, out_path)


if __name__ == "__main__":
    main()
