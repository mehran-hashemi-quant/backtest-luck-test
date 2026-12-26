"""Checks for ONE strategy that was not picked from a search.

Results are in R: profit divided by the money at risk in that trade.
Trades of the same day are often related, so every test works with whole days.
"""
import numpy as np


def _clean(r, day):
    r, day = np.asarray(r, float), np.asarray(day)
    if r.ndim != 1 or r.shape != day.shape:
        raise ValueError("r and day must be one-dimensional and of equal length")
    if len(r) < 2:
        raise ValueError("need at least two trades")
    if not np.isfinite(r).all():
        raise ValueError("r contains missing or infinite values")
    _, code = np.unique(day, return_inverse=True)
    if code.max() == 0:
        raise ValueError("need trades on at least two days")
    return r, code


def day_t_stat(r, day):
    """t statistic of the mean trade, with errors clustered by day."""
    r, code = _clean(r, day)
    residual_by_day = np.bincount(code, r - r.mean())
    error = np.sqrt((residual_by_day ** 2).sum()) / len(r)
    return r.mean() / error if error > 0 else 0.0


def sign_flip_test(r, day, runs=5000, seed=0):
    """One-sided p value: how often do random signs per day do as well?

    Assumes that without an edge a day is as likely to be +x as -x. For strategies
    with a few big wins and many small losses, read it next to the bootstrap interval.
    """
    r, code = _clean(r, day)
    by_day = np.bincount(code, r)
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(runs, len(by_day)))
    return (1 + np.sum(signs @ by_day >= by_day.sum() - 1e-12)) / (runs + 1)


def bootstrap_interval(r, day, level=0.95, runs=5000, seed=0):
    """Interval for the mean trade, resampling whole days."""
    r, code = _clean(r, day)
    total, count = np.bincount(code, r), np.bincount(code)
    pick = np.random.default_rng(seed).integers(0, len(total), size=(runs, len(total)))
    means = total[pick].sum(1) / count[pick].sum(1)
    tail = (1 - level) / 2
    return tuple(np.quantile(means, [tail, 1 - tail]))


def without_best(r, n):
    """Mean trade after the n best trades are removed."""
    r = np.sort(np.asarray(r, float))
    if n >= len(r):
        raise ValueError("cannot remove every trade")
    return r[: len(r) - n].mean()


def profit_factor(r):
    r = np.asarray(r, float)
    loss = -r[r < 0].sum()
    return np.inf if loss == 0 else r[r > 0].sum() / loss


def max_drawdown(r):
    """Largest fall of the running total, in the unit of r."""
    curve = np.concatenate([[0.0], np.cumsum(r)])
    return (np.maximum.accumulate(curve) - curve).max()


def benjamini_hochberg(p):
    """Adjusted p values that control the false discovery rate."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    scaled = p[order] * len(p) / np.arange(1, len(p) + 1)
    adjusted = np.minimum.accumulate(scaled[::-1])[::-1].clip(max=1)
    out = np.empty_like(adjusted)
    out[order] = adjusted
    return out


def holm(p):
    """Adjusted p values that control the chance of ANY false discovery."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    scaled = p[order] * (len(p) - np.arange(len(p)))
    adjusted = np.maximum.accumulate(scaled).clip(max=1)
    out = np.empty_like(adjusted)
    out[order] = adjusted
    return out
