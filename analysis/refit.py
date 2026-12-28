# SPDX-License-Identifier: Apache-2.0
"""Post hoc calibration deletions. Never alter late support."""

import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import BUDGETS, coefficient, csv_text, local, make, optimize, pairs, raw


def trials(data):
    original = pairs(make(data, "train")[0], "WW")
    late = make(data, "late")[0]
    tests = {r: coefficient(pairs(late, r)) for r in ("EE", "EW", "WW")}
    years = sorted({p.year for p in original})
    sites = sorted({s for p in original for s in p.nodes})
    for unit, keys in (("year", years), ("site", sites)):
        h = [
            coefficient(
                [p for p in original if (p.year != key if unit == "year" else key not in p.nodes)]
            )
            for key in keys
        ]
        for k in BUDGETS:
            selected = []
            for z in h:
                t = optimize(k, z)
                selected.append(t if t.risk(z) < local(k) else None)
            options = Counter(t.m if t else 0 for t in selected)
            for group, r in tests.items():
                losses = [t.risk(r) / local(k) if t else Q(1) for t in selected]
                yield dict(
                    unit=unit,
                    k=k,
                    test=group,
                    omissions=len(h),
                    minimum_h=min(h),
                    maximum_h=max(h),
                    choices=" ".join(f"{a}={n}" for a, n in sorted(options.items())),
                    min_ratio=min(losses),
                    max_ratio=max(losses),
                    gains=sum(x < 1 for x in losses),
                    stays=sum(x == 1 for x in losses),
                    losses=sum(x > 1 for x in losses),
                )


if __name__ == "__main__":
    print(csv_text(trials(raw(Path(sys.argv[1])))), end="")
