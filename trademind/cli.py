"""Command-line interface."""

import argparse
import json

import pandas as pd

from .backtesting import BacktestEngine
from .strategies import MovingAverageCross


def main() -> None:
    parser = argparse.ArgumentParser(prog="trademind", description="Quantitative research utilities")
    subparsers = parser.add_subparsers(dest="command", required=True)
    backtest = subparsers.add_parser("backtest", help="backtest a CSV file with date and close columns")
    backtest.add_argument("csv")
    backtest.add_argument("--fast", type=int, default=10)
    backtest.add_argument("--slow", type=int, default=30)
    backtest.add_argument("--cash", type=float, default=10_000)
    backtest.add_argument("--fee", type=float, default=0.001)
    args = parser.parse_args()

    if args.command == "backtest":
        data = pd.read_csv(args.csv, parse_dates=["date"]).set_index("date")
        strategy = MovingAverageCross(fast=args.fast, slow=args.slow)
        result = BacktestEngine(initial_cash=args.cash, fee_rate=args.fee).run(data, strategy)
        print(json.dumps(result.metrics, indent=2))


if __name__ == "__main__":
    main()
