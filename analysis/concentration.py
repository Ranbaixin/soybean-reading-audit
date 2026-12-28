# SPDX-License-Identifier: Apache-2.0
"""Descriptive concentration under shared locations and years. No independence assumption."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import csv_text, hierarchy, make, moments, pairs, raw


def describe(data):
    for when in ("old", "late"):
        d, _ = make(data, when)
        for region in ("WW", "EW", "EE"):
            cohort = ("early" if when == "old" else when) + "_" + region
            records = pairs(d, region)
            by_draw = {u: Counter() for u in ("year", "site", "site_pair", "site_year")}
            by_loss = {u: Counter() for u in by_draw}
            roster_length = []
            for p, w in zip(records, hierarchy(records)):
                codes = tuple(sorted(p.nodes))
                y = p.year
                common = sorted(d[p.sheet][codes[0]].keys() & d[p.sheet][codes[1]].keys())
                roster_length.append(len(common))
                for s in codes:
                    v = [d[p.sheet][s][key] for key in common]
                    variance = moments(v, v)[0]
                    for u, key in zip(by_draw, (y, s, codes, (s, y))):
                        by_draw[u][key] += w / 2
                        by_loss[u][key] += w * variance / 2

            def inverse_hhi(c):
                return sum(c.values()) ** 2 / sum(q * q for q in c.values())

            for u in by_draw:
                x, t = by_draw[u], by_loss[u]
                assert sum(x.values()) == 1 and x.keys() == t.keys()
                yield dict(
                    cohort=cohort,
                    block=u,
                    groups=len(x),
                    min_roster=min(roster_length),
                    max_roster=max(roster_length),
                    draw_max=max(x.values()),
                    draws_inverse_hhi=inverse_hhi(x),
                    local_mse_max=max(t.values()) / sum(t.values()),
                    local_mse_inverse_hhi=inverse_hhi(t),
                )


if __name__ == "__main__":
    print(csv_text(describe(raw(Path(sys.argv[1])))), end="")
