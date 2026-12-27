"""A deliberately small, transparent long-only backtesting engine."""

import math
from dataclasses import dataclass

import pandas as pd

from .strategies import Strategy


@dataclass
class BacktestResult:
    equity: pd.Series
    returns: pd.Series
    positions: pd.Series
    metrics: dict[str, float]


class BacktestEngine:
    """Close-to-close backtester with next-bar signals, fees, and slippage."""

    def __init__(
        self,
        initial_cash: float = 10_000.0,
        fee_rate: float = 0.0,
        slippage: float = 0.0,
        periods_per_year: int = 252,
    ) -> None:
        if not math.isfinite(initial_cash) or initial_cash <= 0:
            raise ValueError("initial_cash must be finite and positive")
        if not math.isfinite(fee_rate) or not math.isfinite(slippage):
            raise ValueError("fee_rate and slippage must be finite")
        if not 0 <= fee_rate < 1 or not 0 <= slippage < 1:
            raise ValueError("fee_rate and slippage must be in [0, 1)")
        if fee_rate + slippage >= 1:
            raise ValueError("fee_rate + slippage must be less than 1")
        if not isinstance(periods_per_year, int) or periods_per_year < 1:
            raise ValueError("periods_per_year must be a positive integer")
        self.initial_cash = float(initial_cash)
        self.fee_rate = float(fee_rate)
        self.slippage = float(slippage)
        self.periods_per_year = periods_per_year

    def run(self, prices: pd.DataFrame, strategy: Strategy) -> BacktestResult:
        if "close" not in prices.columns:
            raise ValueError("prices must contain a 'close' column")
        if not isinstance(prices.index, pd.DatetimeIndex):
            raise TypeError("prices must use a DatetimeIndex")
        close = prices["close"].astype(float)
        if close.empty or not close.map(math.isfinite).all() or (close <= 0).any():
            raise ValueError("close prices must be non-empty, finite, and positive")
        if not close.index.is_monotonic_increasing or close.index.has_duplicates:
            raise ValueError("DatetimeIndex must be increasing and unique")

        signal = strategy.generate_signals(prices).reindex(close.index)
        if signal.isna().any() or not signal.map(math.isfinite).all():
            raise ValueError("strategy signals must be finite")
        if not signal.between(0, 1).all():
            raise ValueError("strategy signals must be target exposures in [0, 1]")

        positions = signal.shift(1).fillna(0.0)
        market_returns = close.pct_change().fillna(0.0)
        turnover = positions.diff().abs().fillna(positions.abs())
        costs = turnover * (self.fee_rate + self.slippage)
        net_returns = positions * market_returns - costs
        equity = self.initial_cash * (1.0 + net_returns).cumprod()
        equity.name = "equity"
        net_returns.name = "returns"
        positions.name = "position"
        metrics = self._metrics(equity, net_returns)
        return BacktestResult(equity, net_returns, positions, metrics)

    def _metrics(self, equity: pd.Series, returns: pd.Series) -> dict[str, float]:
        total_return = float(equity.iloc[-1] / self.initial_cash - 1)
        annualized_volatility = (
            float(returns.std(ddof=1) * math.sqrt(self.periods_per_year))
            if len(returns) > 1
            else 0.0
        )
        mean = float(returns.mean())
        std = float(returns.std(ddof=1))
        sharpe = (
            float(mean / std * math.sqrt(self.periods_per_year))
            if std > 0
            else 0.0
        )
        drawdown = equity / equity.cummax() - 1.0
        return {
            "total_return": total_return,
            "annualized_volatility": annualized_volatility,
            "sharpe_ratio": sharpe,
            "max_drawdown": float(drawdown.min()),
            "final_equity": float(equity.iloc[-1]),
            "periods": float(len(returns)),
        }
