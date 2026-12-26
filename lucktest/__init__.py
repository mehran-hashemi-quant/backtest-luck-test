"""Is a good backtest result real, or just the luckiest of many tries?"""
from .stats import (
    benjamini_hochberg,
    bootstrap_interval,
    day_t_stat,
    holm,
    max_drawdown,
    profit_factor,
    sign_flip_test,
    without_best,
)
from .search import SearchResult, search_test, split_check
from .power import detection_rate, power_table

__version__ = "1.0.0"
__all__ = [
    "benjamini_hochberg", "bootstrap_interval", "day_t_stat", "holm", "max_drawdown",
    "profit_factor", "sign_flip_test", "without_best", "SearchResult", "search_test",
    "split_check", "detection_rate", "power_table",
]
