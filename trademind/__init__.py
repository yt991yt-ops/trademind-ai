"""TradeMind AI: transparent quantitative research tools."""

from .backtesting import BacktestEngine, BacktestResult
from .strategies import MovingAverageCross

__all__ = ["BacktestEngine", "BacktestResult", "MovingAverageCross"]
__version__ = "0.1.0"
