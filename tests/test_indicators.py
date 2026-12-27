import pandas as pd
import pytest

from trademind.indicators import ema, macd, rsi, sma


def test_sma_values():
    result = sma(pd.Series([1, 2, 3, 4]), 2)
    assert result.iloc[0] != result.iloc[0]
    assert result.iloc[1] == 1.5
    assert result.iloc[3] == 3.5


def test_ema_and_macd_shape():
    values = pd.Series(range(1, 50), dtype=float)
    assert ema(values, 5).notna().any()
    assert list(macd(values).columns) == ["macd", "signal", "histogram"]


def test_rsi_bounds():
    result = rsi(pd.Series(range(1, 40), dtype=float), 5).dropna()
    assert ((result >= 0) & (result <= 100)).all()


def test_invalid_window():
    with pytest.raises(ValueError):
        sma(pd.Series([1, 2]), 0)
