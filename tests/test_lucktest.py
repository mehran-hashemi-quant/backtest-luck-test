import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from lucktest import (benjamini_hochberg, bootstrap_interval, day_t_stat, detection_rate, holm,
                      max_drawdown, profit_factor, search_test, sign_flip_test, split_check, without_best)

ROOT = Path(__file__).resolve().parents[1]


def worlds(n, edge=0.0, days=120, variants=30):
    for seed in range(n):
        x = np.random.default_rng(seed).normal(0, 1, (days, variants))
        x[:, 3] += edge
        yield seed, x


def test_search_rarely_cries_wolf():
    calls = [search_test(x, runs=200, seed=s).p_search < 0.05 for s, x in worlds(200)]
    assert np.mean(calls) < 0.11  # 5% expected; 0.11 allows for chance over 200 worlds


def test_ignoring_the_search_is_misleading():
    calls = [search_test(x, runs=200, seed=s).p_alone < 0.05 for s, x in worlds(60)]
    assert np.mean(calls) > 0.6


def test_search_finds_a_strong_edge():
    found = [(r.best == 3 and r.p_search < 0.05) for r in (search_test(x, runs=200, seed=s) for s, x in worlds(40, 0.5))]
    assert np.mean(found) > 0.9


def test_copies_of_one_variant_do_not_count_as_new_tries():
    x = np.random.default_rng(1).normal(0.15, 1, (200, 1))
    one, copies = search_test(x, runs=500), search_test(np.repeat(x, 50, axis=1), runs=500)
    assert one.p_search == copies.p_search


def test_same_seed_same_answer():
    _, x = next(worlds(1))
    assert search_test(x, runs=100, seed=7).p_search == search_test(x, runs=100, seed=7).p_search


def test_flat_variant_is_harmless():
    _, x = next(worlds(1))
    x[:, 0] = 0
    assert np.isfinite(search_test(x, runs=50).luck_t).all()


def test_split_check_shows_decay_without_edge():
    a, b, _ = np.mean([split_check(x) for _, x in worlds(60)], axis=0)
    assert a > 0.1 and abs(b) < 0.03


def test_sign_flip_error_rate():
    p = [sign_flip_test(np.random.default_rng(s).normal(0, 1, 80), np.arange(80), runs=300, seed=s) for s in range(300)]
    assert 0.02 < np.mean(np.array(p) < 0.05) < 0.09


def test_trades_of_one_day_do_not_add_evidence():
    r = np.random.default_rng(0).normal(0.3, 1, 60)
    day = np.arange(60)
    assert day_t_stat(np.repeat(r, 5), np.repeat(day, 5)) == pytest.approx(day_t_stat(r, day))


def test_bootstrap_interval_contains_the_mean():
    r = np.random.default_rng(0).normal(0.2, 1, 200)
    low, high = bootstrap_interval(r, np.arange(200))
    assert low < r.mean() < high


def test_small_numbers_by_hand():
    r = [2, -1, -1, 2, -1]
    assert profit_factor(r) == pytest.approx(4 / 3)
    assert max_drawdown(r) == 2
    assert without_best(r, 2) == -1


def test_adjusted_p_values_by_hand():
    p = [0.01, 0.04, 0.03, 0.005]
    assert holm(p) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert benjamini_hochberg(p) == pytest.approx([0.02, 0.04, 0.04, 0.02])


def test_power_grows_with_trades_and_is_low_without_edge():
    rates = [detection_rate(0.16, n) for n in (50, 200, 1000)]
    assert rates == sorted(rates) and rates[-1] > 0.9
    assert detection_rate(0.0, 400) < 0.08


@pytest.mark.parametrize("bad", [([1, 2], [1]), ([1.0], [1]), ([1, np.nan], [1, 2]), ([1, 2], [1, 1])])
def test_bad_input_is_refused(bad):
    with pytest.raises(ValueError):
        day_t_stat(*bad)


@pytest.mark.parametrize("command, expected", [
    (["one", "examples/one_strategy.csv"], "unlikely to be luck"),
    (["search", "examples/search_no_edge.csv"], "without any edge"),
    (["search", "examples/search_real_edge.csv"], "beats what luck"),
    (["power"], "0.16"),
])
def test_command_line(command, expected):
    done = subprocess.run([sys.executable, "-m", "lucktest", *command], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0 and expected in done.stdout
