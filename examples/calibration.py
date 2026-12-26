"""Does the tool itself tell the truth? Run it on many searches with a known answer."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from examples.make_examples import variants  # noqa: E402
from lucktest import search_test  # noqa: E402

WORLDS = 400


def share_called_real(edge):
    alone = corrected = right = 0
    for seed in range(WORLDS):
        rng = np.random.default_rng(10_000 + seed)
        x = variants(rng, edge_in=57 if edge else None, edge=edge)
        res = search_test(x, runs=300, seed=seed)
        alone += res.p_alone < 0.05
        corrected += res.p_search < 0.05
        right += res.p_search < 0.05 and res.best == 57
    return alone / WORLDS, corrected / WORLDS, right / WORLDS


if __name__ == "__main__":
    print("true edge a day   called real if you ignore the search   with the search counted   right variant")
    for edge in (0.0, 0.10, 0.20, 0.30, 0.40):
        a, c, r = share_called_real(edge)
        print(f"{edge:14.2f}   {a:37.1%}   {c:23.1%}   {r:13.1%}")
