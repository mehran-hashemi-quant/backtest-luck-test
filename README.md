![backtest-luck-test](social_v2_backtest-luck-test.jpg)
# Backtest luck test

[![tests](https://github.com/mehran-hashemi-quant/backtest-luck-test/actions/workflows/tests.yml/badge.svg)](https://github.com/mehran-hashemi-quant/backtest-luck-test/actions/workflows/tests.yml)

**Try 200 trading ideas with no edge at all, and the best one will still look like a winner.
This tool tells you how good "best of 200" has to be before you should believe it.**

![Two searches of 200 variants. Left: no edge, yet the best variant makes +50 R. Right: one real edge is found.](images/best_of_200.png)

On the left, nothing has an edge. The best variant still earns +50 R in a year, with a p value of 0.003
if you forget the other 199. Counting the whole search, the p value is 0.11: not evidence.
On the right, one variant has a real edge, and the same test finds it.

## Does the tool itself tell the truth?

I ran it on 400 synthetic searches at each edge size, where the right answer is known.

| True daily edge of one variant (R) | "Real" if you ignore the search | "Real" with the search counted | Right variant found |
|---:|---:|---:|---:|
| 0.00 | 99.8% | **3.8%** | – |
| 0.10 | 99.8% | 5.5% | 1.8% |
| 0.20 | 100% | 37.5% | 35.0% |
| 0.30 | 100% | 87.2% | 86.5% |
| 0.40 | 100% | 99.5% | 99.2% |

With no edge it raises a false alarm 3.8% of the time (target: 5%). The third row matters just as much:
a real but small edge is missed more often than it is found. Reproduce with `python examples/calibration.py` (about a minute).

## Run it

```bash
pip install -e .
python -m lucktest search examples/search_no_edge.csv     # best of many variants
python -m lucktest one examples/one_strategy.csv          # one strategy, no search
python -m lucktest power                                  # how many trades are enough?
```

```text
variants tried 200   days 250
best variant: v007   total +49.8 R   t 3.27
p value if it were the only one tried   0.003
p value after counting the whole search 0.111
ten best of the first half: +0.193 R a day, then -0.045 in the second half (all variants +0.009)
VERDICT: a search this large finds a winner this good without any edge
```

**Your own data.** `search` needs a CSV with a `date` column and one column per variant (result of that day,
0 when there was no trade). `one` needs the columns `date` and `r` (profit divided by the money at risk).

**Include every variant you tried.** If you leave out the failures, the answer is wrong, and no tool can see that.

## How many trades are enough?

Chance to notice a real edge, for trades that end at +2 R or −1 R:

| True edge | 50 trades | 100 | 200 | 400 | 1,000 | 2,000 |
|---:|---:|---:|---:|---:|---:|---:|
| +0.05 R | 7% | 9% | 10% | 16% | 29% | 47% |
| +0.10 R | 11% | 15% | 22% | 38% | 70% | 93% |
| +0.16 R | 18% | 27% | 42% | 69% | 97% | 100% |
| +0.25 R | 31% | 49% | 74% | 96% | 100% | 100% |

"No edge found in 100 trades" is often just "not enough trades".

## How it works

| Question | Method | Code |
|---|---|---|
| Is the best of N real? | Set every variant's average to zero, resample days in blocks, record the best t each time. White's Reality Check (2000) with a studentised statistic and the stationary bootstrap (Politis and Romano, 1994) | [`search.py`](lucktest/search.py) |
| Is one strategy real? | t statistic clustered by day, random signs per day, day bootstrap, result without the best 5 trades | [`stats.py`](lucktest/stats.py) |
| Many separate p values? | Holm and Benjamini–Hochberg | [`stats.py`](lucktest/stats.py) |
| Does the winner survive? | Choose on the first half, check on the second | [`search.py`](lucktest/search.py) |
| Is there enough data? | Plant a known edge and count how often it is seen | [`power.py`](lucktest/power.py) |

Two choices matter most. Days are resampled, not trades, because trades of one day are often the same bet.
And all variants keep the same days, so 50 copies of one idea do not count as 50 tries.

The tests check the statistics, not only the code: false-alarm rate, detection of a planted edge,
hand-calculated examples, and copies that must not change the answer.

## Limits

- It cannot repair a wrong backtest. Look-ahead, missing costs and unrealistic fills pass straight through.
- It assumes the days are broadly alike. A market that changes its character breaks that.
- The random-sign test expects wins and losses of similar shape. For rare big wins, read the bootstrap interval too.
- A low p value is a reason to keep testing. It is not a forecast.

## Where it comes from

I needed this in my own research on gold: see [gold-research-notes](https://github.com/mehran-hashemi-quant/gold-research-notes).
This repository is a clean, separate version with synthetic data. It contains no market data and no strategy.

Mehran Hashemi.
MIT licence. Not financial advice.
