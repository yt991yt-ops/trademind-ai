"""Strategy interfaces and built-in examples."""

from dataclasses import dataclass

import pandas as pd

from .indicators import sma


class Strategy:
    """Base strategy. Return a Series of target exposures between 0 and 1."""

    def generate_signals(self, prices: pd.DataFrame) -> pd.Series:
        raise NotImplementedError


@dataclass
class MovingAverageCross(Strategy):
    """Long when fast SMA is above slow SMA; otherwise hold cash."""

    fast: int = 10
    slow: int = 30

    def __post_init__(self) -> None:
        if self.fast < 1 or self.slow < 1 or self.fast >= self.slow:
            raise ValueError("require 1 <= fast < slow")

    def generate_signals(self, prices: pd.DataFrame) -> pd.Series:
        close = prices["close"].astype(float)
        return (sma(close, self.fast) > sma(close, self.slow)).astype(float).rename("signal")
