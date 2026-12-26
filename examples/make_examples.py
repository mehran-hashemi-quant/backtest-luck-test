"""Creates the three example files. All numbers are synthetic; no market data is used."""
import csv
import datetime as dt
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DAYS, VARIANTS = 250, 200


def dates(n):
    day, out = dt.date(2025, 1, 1), []
    while len(out) < n:
        if day.weekday() < 5:
            out.append(day.isoformat())
        day += dt.timedelta(1)
    return out


def variants(rng, edge_in=None, edge=0.0):
    """Groups of variants share part of their result, as neighbouring settings do."""
    shared = rng.normal(0, 1, (DAYS, VARIANTS // 10)).repeat(10, axis=1)
    x = 0.6 * shared + 0.8 * rng.normal(0, 1, (DAYS, VARIANTS))
    if edge_in is not None:
        x[:, edge_in] += edge
    return x.round(3)


def write(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(rows)


def main():
    rng = np.random.default_rng(2026)
    names = [f"v{i:03d}" for i in range(VARIANTS)]
    for file, args in (("search_no_edge.csv", {}), ("search_real_edge.csv", dict(edge_in=57, edge=0.38))):
        write(file, ["date", *names], ([d, *row] for d, row in zip(dates(DAYS), variants(rng, **args))))
    r = np.where(rng.random(300) < 0.42, 2.0, -1.0)
    day = np.sort(rng.integers(0, DAYS, 300))
    write("one_strategy.csv", ["date", "r"], ([dates(DAYS)[d], x] for d, x in zip(day, r)))


if __name__ == "__main__":
    main()
