# SPDX-License-Identifier: Apache-2.0
"""Post hoc analysis of target-site weighting and possible directional changes."""

import argparse
import sys
from collections import Counter
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (
    BUDGETS,
    HERE,
    coefficient,
    csv_text,
    group,
    hierarchy,
    local,
    make,
    moments,
    optimize,
    pairs,
    raw,
    train,
)


def split(seq, d):
    """One row per unordered pair. E comes first in E-W comparisons."""
    out = []
    for p in seq:
        a, b = sorted(p.nodes, key=group)
        sd = d[p.sheet]
        ids = sorted(sd[a].keys() & sd[b].keys())
        x = [sd[a][i] for i in ids]
        y = [sd[b][i] for i in ids]
        u = moments(x, x)[0]
        v = moments(y, y)[0]
        assert (u + v) / 2 == p.v
        out.append((a, b, u, v, p.c))
    return out


def distribution(seq, obs, mode):
    degree = Counter(s for p in seq for s in p.nodes)
    ca = cb = cross = Q(0)
    total = 0
    for (a, b, x, y, z), w in zip(obs, hierarchy(seq)):
        u = Q(1, len(degree) * degree[a])
        v = Q(1, len(degree) * degree[b])
        wa, wb = {
            "main": (w / 2, w / 2),
            "pairs": (Q(1, 2 * len(seq)),) * 2,
            "fair_after_site": ((u + v) / 2,) * 2,
            "target_site": (u, v),
            "E_target": (w, 0),
            "W_target": (0, w),
        }[mode]
        ca += wa * x + wb * y
        cb += wa * y + wb * x
        cross += (wa + wb) * z
        total += wa + wb
    assert total == 1 and ca * cb > cross * cross
    return ca, cb, cross


def components(t):
    u = 1 + t.m * t.a * t.a + (t.n - t.m) * t.u * t.u
    v = t.b * t.b * local(t.m)
    assert u + v == t.x
    return u, v


def regret(mom, t):
    x, y, c = mom
    a, b = components(t)
    return (a - local(t.k)) * x + b * y - t.z * c


def best(k, q):
    """Oracle cost in multiples of the oriented local variance. q is squared correlation."""
    return min(
        [(local(k), 0)]
        + [
            ((1 - q) / (1 - (1 - q) / (k - m) - q / (m + 1)), m)
            for m in range(1, (k - 1) // 2 + 1)
        ]
    )


def role_rows(late, h):
    for region in ["EE", "EW"]:
        seq = pairs(late, region)
        obs = split(seq, late)
        modes = (
            ["main", "pairs", "fair_after_site", "target_site"]
            if region == "EE"
            else ["main", "E_target", "W_target"]
        )
        for k in BUDGETS:
            t = optimize(k, h)
            ref = regret(distribution(seq, obs, "main"), t)
            for mode in modes:
                x, y, c = distribution(seq, obs, mode)
                delta = regret((x, y, c), t)
                correlation2 = c * c / (x * y)
                oracle, count = best(k, correlation2)
                assert (oracle < local(k)) == (correlation2 * (k * k + 3) > 4)
                weight = ref / (ref - delta) if ref * delta < 0 else "NA"
                yield dict(
                    region=region,
                    weighting=mode,
                    k=k,
                    donor_over_local_variance=y / x,
                    normalized_covariance=float(c / x) / sqrt(float(y / x)),
                    mixed_ratio=1 + delta / (x * local(k)),
                    oracle_ratio=oracle / local(k),
                    oracle_remote_peers=count,
                    main_to_this_zero=weight,
                )


def perturb(late, h):
    for region in ["EE", "EW"]:
        seq = pairs(late, region)
        obs = split(seq, late)
        w = hierarchy(seq)
        mom = distribution(seq, obs, "main")
        spread = sum(v * abs(x - y) for v, (_, _, x, y, _) in zip(w, obs))
        for k in BUDGETS:
            t = optimize(k, h)
            a, b = components(t)
            change = regret(mom, t)
            slope = spread * abs(a - local(k) - b)
            zero = abs(change) / slope if slope > 0 and 2 * abs(change) <= slope else "NA"
            base = local(k) * mom[0]
            yield dict(
                region=region,
                k=k,
                fair_change=change / base,
                slope=slope / base,
                min_change=(change - slope / 2) / base,
                max_change=(change + slope / 2) / base,
                first_possible_tie=zero,
            )


def frontier(late, h):
    for region in ["EE", "EW", "WW"]:
        seq = pairs(late, region)
        rho = coefficient(seq)
        for k in range(3, 16):
            t = optimize(k, h)
            threshold = Q(4, k * k + 3)
            chosen = t.risk(h) < local(k)
            assert chosen == (h * h > threshold)
            oracle, m = best(k, rho * rho)
            assert oracle == min(local(k), optimize(k, rho).risk(rho))
            yield dict(
                region=region,
                k=k,
                prior_remote_peers=t.m if chosen else 0,
                threshold=sqrt(float(threshold)),
                mixed_ratio=t.risk(rho) / local(k),
                policy_ratio=t.risk(rho) / local(k) if chosen else Q(1),
                oracle_remote_peers=m,
                oracle_ratio=oracle / local(k),
            )


def process(path):
    data = raw(path)
    h, _, _ = train(data)
    d, _ = make(data, "late")
    for name, fun in [("roles", role_rows), ("orientation", perturb), ("frontier", frontier)]:
        yield name + ".csv", csv_text(fun(d, h))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, help="New directory for computed aggregate tables")
    args = parser.parse_args()
    if args.out is not None:
        args.out.mkdir()
    for name, table in process(args.csv):
        if args.out:
            with (args.out / name).open("x", newline="") as f:
                f.write(table)
        else:
            assert (HERE / name).read_text() == table
        print(name, "verified" if not args.out else "written")
