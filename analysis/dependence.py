# SPDX-License-Identifier: Apache-2.0
"""Overlapping site-year weight perturbations. All sign decisions use integers."""

import sys
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (
    BUDGETS,
    coefficient,
    csv_text,
    hierarchy,
    local,
    make,
    optimize,
    pairs,
    raw,
    train,
)

D = 2048


def vertices(records, action, sites, years):
    """For each site subset, tabulate per-year total, incident and internal contrast."""
    weights = hierarchy(records)
    losses = [
        w * ((action.x - local(action.k)) * p.v - action.z * p.c) for w, p in zip(weights, records)
    ]
    common = lcm(*(f.denominator for f in losses))
    direction = 1 if sum(losses) > 0 else -1
    edges = []
    annual = [0] * len(years)
    for p, f in zip(records, losses):
        w = direction * f.numerator * (common // f.denominator)
        idx = years.index(p.year)
        mask = sum(1 << sites.index(s) for s in p.nodes)
        assert mask.bit_count() == 2
        edges.append((idx, mask, w))
        annual[idx] += w
    assert sum(annual) > 0
    total = [x * D * D for x in annual]
    for mask in range(1 << len(sites)):
        incident = [0] * len(years)
        internal = incident.copy()
        for y, bits, w in edges:
            shared = mask & bits
            if shared:
                incident[y] += w
            if shared == bits:
                internal[y] += w
        # t = D(L-1). A single site change contributes D*t,
        # both endpoints contribute 2*D*t+t*t.
        coefs = tuple((g, (x + b) * D, b) for g, x, b in zip(total, incident, internal))
        yield coefs, (sum(total), (sum(incident) + sum(internal)) * D, sum(internal))


def classify(states, t, mode):
    """Return -1 if a reversal exists, 0 if the extreme is a tie, +1 otherwise."""
    tied = False
    for annual, combined in states:
        if mode == "sites":
            a, b, c = combined
            value = a + b * t + c * t * t
        else:
            value = 0
            for a, b, c in annual:
                g = a + t * (b + c * t)
                value += g * (D + t if g < 0 else D)
        if value < 0:
            return -1
        if not value:
            tied = True
        if mode == "years":
            break
    return 0 if tied else 1


def cutoff(states, mode):
    # The feasible weight sets grow with L.
    signs = {}

    def sign(t):
        if t not in signs:
            signs[t] = classify(states, t, mode)
        return signs[t]

    assert sign(0) == 1
    probes = [sign(t) for t in (D // 4, D // 2, D, 3 * D)]
    table = {1: "stable", 0: "tie", -1: "reversal"}
    out = {k: table[x] for k, x in zip(["L1_25", "L1_5", "L2", "L4"], probes)}
    if probes[-1] == 1:
        return dict(**out, strictly_above=4, at_most="NA")
    a, b = 0, 3 * D
    while b - a > 1:
        m = (a + b) // 2
        if sign(m) > 0:
            a = m
        else:
            b = m
    assert sign(a) == 1 and sign(b) <= 0
    return dict(**out, strictly_above=1 + Q(a, D), at_most=1 + Q(b, D))


def process(rows):
    h, _, _ = train(rows)
    d, _ = make(rows, "late")
    records = pairs(d, "EE")
    sites = sorted({s for p in records for s in p.nodes})
    years = sorted({p.year for p in records})
    assert len(sites) == len(years) == 14
    deletions = [
        coefficient([p for p in records if site not in p.nodes and year != p.year])
        for site, year in product(sites, years)
    ]
    deletion_rows = []
    bounds = []
    for k in BUDGETS:
        action = optimize(k, h)
        ratios = [action.risk(z) / local(k) for z in deletions]
        deletion_rows.append(
            dict(
                k=k,
                deletions=len(ratios),
                min_ratio=min(ratios),
                max_ratio=max(ratios),
                gains=sum(v < 1 for v in ratios),
                ties=sum(v == 1 for v in ratios),
                losses=sum(v > 1 for v in ratios),
            )
        )
        states = list(vertices(records, action, sites, years))
        assert len(states) == 16384
        for mode in ("sites", "years", "joint"):
            bounds.append(dict(k=k, blocks=mode, **cutoff(states, mode)))
        del states
    return {"cross-deletion.csv": csv_text(deletion_rows), "shared.csv": csv_text(bounds)}


if __name__ == "__main__":
    for name, content in process(raw(Path(sys.argv[1]))).items():
        if len(sys.argv) > 2:
            with (Path(sys.argv[2]) / name).open("x", newline="") as stream:
                stream.write(content)
        else:
            assert Path(__file__).with_name(name).read_text() == content
        print(name, "computed", flush=True)
