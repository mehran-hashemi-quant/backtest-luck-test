"""Command line:  python -m lucktest one|search|power ..."""
import argparse
import csv

import numpy as np

from . import power, search, stats


def read_trades(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"date", "r"} <= set(rows[0]):
        raise SystemExit("the file needs the columns: date, r")
    return np.array([float(x["r"]) for x in rows]), np.array([x["date"][:10] for x in rows])


def read_daily(path):
    with open(path, newline="") as f:
        names, *rows = list(csv.reader(f))
    return names[1:], np.array([[float(v) for v in row[1:]] for row in rows])


def one(args):
    r, day = read_trades(args.file)
    low, high = stats.bootstrap_interval(r, day, seed=args.seed)
    p = stats.sign_flip_test(r, day, seed=args.seed)
    print(f"trades {len(r)}   days {len(set(day))}   win rate {np.mean(r > 0):.0%}")
    print(f"mean {r.mean():+.3f} R   profit factor {stats.profit_factor(r):.2f}   "
          f"max drawdown {stats.max_drawdown(r):.1f} R")
    print(f"95% interval of the mean: {low:+.3f} to {high:+.3f} R")
    print(f"t by day {stats.day_t_stat(r, day):.2f}   luck p value {p:.3f}")
    if len(r) > 10:
        print(f"mean without the best 5 trades {stats.without_best(r, 5):+.3f} R")
    good = low > 0 and p < 0.05
    print("VERDICT:", "unlikely to be luck, IF this was the only version you tried" if good
          else "luck is a good enough explanation, or there is not enough data")


def many(args):
    names, x = read_daily(args.file)
    res = search.search_test(x, runs=args.runs, block=args.block, seed=args.seed)
    a, b, everyone = search.split_check(x)
    print(f"variants tried {res.variants}   days {len(x)}")
    print(f"best variant: {names[res.best]}   total {x[:, res.best].sum():+.1f} R   t {res.t_best:.2f}")
    print(f"p value if it were the only one tried   {res.p_alone:.3f}")
    print(f"p value after counting the whole search {res.p_search:.3f}")
    print(f"ten best of the first half: {a:+.3f} R a day, then {b:+.3f} in the second half "
          f"(all variants {everyone:+.3f})")
    print("VERDICT:", "the winner beats what luck alone gives" if res.p_search < 0.05
          else "a search this large finds a winner this good without any edge")


def power_cmd(args):
    sizes = (50, 100, 200, 400, 1000, 2000)
    print("chance to notice a real edge\n" + "true edge " + "".join(f"{n:>8}" for n in sizes) + "  trades")
    for edge in args.edge:
        row = "".join(f"{power.detection_rate(edge, n, seed=args.seed):8.0%}" for n in sizes)
        print(f"{edge:+.2f} R   {row}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="lucktest", description=__doc__)
    p.add_argument("--seed", type=int, default=0)
    sub = p.add_subparsers(required=True)
    c = sub.add_parser("one", help="one strategy: CSV with date, r")
    c.add_argument("file"); c.set_defaults(run=one)
    c = sub.add_parser("search", help="best of many: CSV with date and one column per variant")
    c.add_argument("file"); c.add_argument("--runs", type=int, default=1000)
    c.add_argument("--block", type=float, default=5); c.set_defaults(run=many)
    c = sub.add_parser("power", help="how many trades are enough?")
    c.add_argument("--edge", type=float, nargs="+", default=[0.0, 0.05, 0.10, 0.16, 0.25])
    c.set_defaults(run=power_cmd)
    args = p.parse_args(argv)
    args.run(args)
    return 0
