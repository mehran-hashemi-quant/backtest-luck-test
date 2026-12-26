"""Checks for the BEST of many tried variants.

The question is not "is this variant good?" but "how good would the best variant
look if none of them had an edge?". The answer comes from resampling the days after
the average of every variant has been set to zero (White's Reality Check, 2000, with
the statistic divided by its own error). Days are drawn in blocks (Politis and
Romano, 1994) and all variants keep the same days, so their overlap is preserved.
"""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SearchResult:
    best: int            # column of the best variant
    t_best: float        # its t statistic
    p_alone: float       # p value if it had been the only variant ever tried
    p_search: float      # p value after counting every variant that was tried
    variants: int
    luck_t: np.ndarray   # best t in every no-edge world


def _t(x):
    sd = x.std(axis=0, ddof=1)
    return np.divide(x.mean(axis=0) * np.sqrt(len(x)), sd, out=np.zeros_like(sd), where=sd > 0)


def _block_rows(rng, days, block):
    """Row numbers of one resampled history (stationary bootstrap)."""
    start = rng.integers(0, days, size=days)
    new_block = rng.random(days) < 1 / block
    new_block[0] = True
    last = np.maximum.accumulate(np.where(new_block, np.arange(days), 0))
    return (start[last] + np.arange(days) - last) % days


def search_test(daily, runs=1000, block=5, seed=0):
    """daily: one row per day, one column per variant, value = result of that day."""
    x = np.asarray(daily, float)
    if x.ndim != 2 or len(x) < 20:
        raise ValueError("need a table with at least 20 days")
    if not np.isfinite(x).all():
        raise ValueError("use 0 for days without a trade, not an empty cell")
    observed = _t(x)
    best = int(observed.argmax())
    no_edge = x - x.mean(axis=0)
    rng = np.random.default_rng(seed)
    luck, alone = np.empty(runs), np.empty(runs)
    for i in range(runs):
        t = _t(no_edge[_block_rows(rng, len(x), block)])
        luck[i], alone[i] = t.max(), t[best]
    p = lambda sample: (1 + np.sum(sample >= observed[best])) / (runs + 1)
    return SearchResult(best, float(observed[best]), p(alone), p(luck), x.shape[1], luck)


def split_check(daily, top=10):
    """Pick the best variants on the first half, then look at the second half.

    Returns (mean result of the picks in half 1, the same picks in half 2,
    all variants in half 2).
    """
    x = np.asarray(daily, float)
    half = len(x) // 2
    first, second = x[:half], x[half:]
    picks = np.argsort(-_t(first))[:top]
    return first[:, picks].mean(), second[:, picks].mean(), second.mean()
