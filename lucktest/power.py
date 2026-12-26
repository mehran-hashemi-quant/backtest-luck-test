"""How many trades are needed before "no edge found" means anything?"""
import numpy as np


def detection_rate(edge, trades, win=2.0, loss=-1.0, t_needed=1.645, runs=4000, seed=0):
    """Share of simulated histories in which a REAL edge is noticed.

    Every trade ends at `win` or `loss` (in R). The win rate is set so that the true
    mean is `edge`. A history counts as "noticed" when its t statistic passes t_needed.
    """
    rate = (edge - loss) / (win - loss)
    if not 0 < rate < 1:
        raise ValueError("this edge is impossible with these win and loss sizes")
    wins = np.random.default_rng(seed).binomial(trades, rate, size=runs)
    share = wins / trades
    mean = share * win + (1 - share) * loss
    sd = (win - loss) * np.sqrt(share * (1 - share) * trades / (trades - 1))
    t = np.divide(mean * np.sqrt(trades), sd, out=np.zeros(runs), where=sd > 0)
    return float((t >= t_needed).mean())


def power_table(edges=(0.0, 0.05, 0.10, 0.16, 0.25), trades=(50, 100, 200, 400, 1000), **kw):
    return {e: {n: detection_rate(e, n, **kw) for n in trades} for e in edges}
