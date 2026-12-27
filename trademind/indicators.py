"""Common technical indicators implemented with pandas."""

import pandas as pd


def sma(series: pd.Series, window: int) -> pd.Series:
    """Simple moving average; values are NaN until a full window is available."""
    _check_window(window)
    return series.astype(float).rolling(window=window, min_periods=window).mean()


def ema(series: pd.Series, span: int) -> pd.Series:
    """Exponentially weighted moving average."""
    _check_window(span)
    return series.astype(float).ewm(span=span, adjust=False, min_periods=span).mean()


def rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """Wilder-style RSI using exponentially smoothed gains and losses."""
    _check_window(window)
    delta = series.astype(float).diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)
    avg_gain = gains.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    avg_loss = losses.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    relative_strength = avg_gain / avg_loss.where(avg_loss != 0)
    values = 100 - (100 / (1 + relative_strength))
    values = values.mask((avg_loss == 0) & (avg_gain > 0), 100.0)
    values = values.mask((avg_gain == 0) & (avg_loss > 0), 0.0)
    values = values.mask((avg_gain == 0) & (avg_loss == 0), 50.0)
    return values


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """Return MACD line, signal line, and histogram."""
    if fast >= slow:
        raise ValueError("fast must be smaller than slow")
    line = ema(series, fast) - ema(series, slow)
    signal_line = line.ewm(span=signal, adjust=False, min_periods=signal).mean()
    return pd.DataFrame({"macd": line, "signal": signal_line, "histogram": line - signal_line})


def _check_window(window: int) -> None:
    if not isinstance(window, int) or window < 1:
        raise ValueError("window must be a positive integer")
