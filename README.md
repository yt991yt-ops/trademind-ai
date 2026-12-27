# TradeMind AI

**An open-source Python toolkit for transparent quantitative trading research.**

TradeMind AI helps researchers inspect price data, calculate technical indicators, prototype rule-based strategies, and evaluate them with a simple backtester. The project prioritizes readable code, reproducible examples, and honest reporting of assumptions.

## Features

- SMA, EMA, RSI, and MACD indicators.
- Moving-average crossover example strategy.
- Long-only backtesting with cash accounting, fees, and slippage.
- Total return, annualized volatility, Sharpe ratio, and maximum drawdown metrics.
- CSV command-line workflow and deterministic unit tests.

## Install

Python 3.10+ is required.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
pytest
```

## Run the example

```bash
trademind backtest examples/sample_prices.csv --fast 10 --slow 30
```

The sample prices are synthetic and are not a representation of a real asset.

## Python API

```python
import pandas as pd
from trademind.backtesting import BacktestEngine
from trademind.strategies import MovingAverageCross

prices = pd.read_csv("prices.csv", parse_dates=["date"]).set_index("date")
result = BacktestEngine(initial_cash=10_000, fee_rate=0.001).run(
    prices, MovingAverageCross(fast=10, slow=30)
)
print(result.metrics)
```

The input DataFrame must have a DatetimeIndex and a positive `close` column. Signals are shifted by one bar before positions are applied, so a close-derived signal is not filled on that same close. The current engine models fractional units, long-only exposure, and close-to-close returns; it does not model every real-world execution constraint.

## Development

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance and [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Roadmap

- [ ] Additional indicators and strategy examples
- [ ] Walk-forward evaluation and benchmark comparisons
- [ ] More realistic order and execution models
- [ ] Optional market-data provider integrations
- [ ] Reproducible research notebooks

## Disclaimer

TradeMind AI is for education and research only. It is not financial, investment, legal, or tax advice and does not place trades. Backtests are hypothetical, depend on assumptions, and do not predict future results. Review and test all code independently before relying on its output.

## License

MIT. See [LICENSE](LICENSE).
