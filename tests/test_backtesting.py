import pandas as pd
import pytest

from trademind.backtesting import BacktestEngine
from trademind.strategies import MovingAverageCross, Strategy


class AlwaysLong(Strategy):
    def generate_signals(self, prices):
        return pd.Series(1.0, index=prices.index)


def prices(values):
    return pd.DataFrame({"close": values}, index=pd.date_range("2024-01-01", periods=len(values)))


def test_signal_is_applied_one_bar_later():
    result = BacktestEngine().run(prices([100, 110, 121]), AlwaysLong())
    assert result.positions.tolist() == [0.0, 1.0, 1.0]
    assert result.equity.iloc[-1] == pytest.approx(12_100)


def test_fee_reduces_equity_on_entry():
    no_fee = BacktestEngine().run(prices([100, 110]), AlwaysLong())
    with_fee = BacktestEngine(fee_rate=0.01).run(prices([100, 110]), AlwaysLong())
    assert with_fee.equity.iloc[-1] < no_fee.equity.iloc[-1]


def test_invalid_strategy_parameters():
    with pytest.raises(ValueError):
        MovingAverageCross(fast=20, slow=10)


def test_requires_datetime_index():
    frame = pd.DataFrame({"close": [1, 2]})
    with pytest.raises(TypeError):
        BacktestEngine().run(frame, AlwaysLong())


def test_rejects_non_finite_prices():
    with pytest.raises(ValueError, match="finite"):
        BacktestEngine().run(prices([100, float("inf")]), AlwaysLong())


def test_rejects_empty_prices():
    frame = pd.DataFrame({"close": []}, index=pd.DatetimeIndex([]))
    with pytest.raises(ValueError, match="non-empty"):
        BacktestEngine().run(frame, AlwaysLong())
