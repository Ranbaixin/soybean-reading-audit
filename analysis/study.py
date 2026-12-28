# SPDX-License-Identifier: Apache-2.0
"""Evaluate the preselected use of a second site, including archive coverage."""

import argparse
import sys
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (
    BUDGETS,
    HERE,
    Plan,
    coefficient,
    csv_text,
    features,
    group,
    hierarchy,
    local,
    make,
    moments,
    optimize,
    paired,
    pairs,
    raw,
    train,
)


def points(test, k, fitted):
    mixed = optimize(k, fitted)
    bought = mixed.risk(fitted) < local(k)
    anchor = paired(k, fitted)
    single = Plan(k, (k - 1) // 2, Q(2, k - 1), 0, Q(1))
    baseline = local(k)
    hindsight = optimize(k, test)
    selected = mixed.risk(test) if bought else baseline
    hindsight_best = min(hindsight.risk(test), baseline)
    assert (hindsight_best < baseline) == (test**2 * (k * k + 3) > 4)
    assert (paired(k, test).risk(test) < baseline) == (test**2 * k > 1)
    assert selected >= hindsight_best
    return dict(
        k=k,
        rho=test,
        m=mixed.m,
        policy="mixed" if bought else "local",
        mixed_break_even=(mixed.x - baseline) / mixed.z,
        mixed_ratio=mixed.risk(test) / baseline,
        policy_ratio=selected / baseline,
        matched_peers_ratio=anchor.risk(test) / baseline,
        paired_unit_ratio=single.risk(test) / baseline,
        paired_vs_cheap=anchor.risk(test) / local(anchor.m),
        substituted_ratio=mixed.risk(test, "substitute") / baseline,
        disjoint_ratio=mixed.risk(test, "disjoint") / baseline,
        hindsight_ratio=hindsight_best / baseline,
        policy_regret=(selected - hindsight_best) / baseline,
    )


def support(seq, d, training):
    names, matched = features(seq, d)
    return dict(
        pairs=len(seq),
        matched_repetitions=matched,
        **{k: len(v) for k, v in names.items()},
        **{k + "_in_calibration": len(v & training[k]) for k, v in names.items()},
    )


def directional_risks(seq, d, k, fitted):
    """Equal target sites, then equal incident pairs per site. Directions can have different variances."""
    T = optimize(k, fitted)
    z = 1 + T.m * T.a**2 + (T.n - T.m) * T.u**2
    w = T.b**2 * local(T.m)
    degree = Counter(site for p in seq for site in p.nodes)
    A = B = C = Q(0)
    for p in seq:
        left, right = (d[p.sheet][s] for s in p.nodes)
        keys = sorted(left.keys() & right.keys())
        a = [left[i] for i in keys]
        b = [right[i] for i in keys]
        Va = moments(a, a)[0]
        Vb = moments(b, b)[0]
        assert (Va + Vb) / 2 == p.v
        for u, v, s in ((Va, Vb, p.left), (Vb, Va, p.right)):
            A += u / degree[s]
            B += v / degree[s]
            C += p.c / degree[s]
    return (z * A + w * B - T.z * C) / (A * local(k))


def sensitivity(seq, d, extra, fitted):
    subsets = [
        ("both_rosters_identical", [p for p in seq if p.identical]),
        ("rosters_differ", [p for p in seq if not p.identical]),
        ("same_region_suffix", [p for p in seq if p.suffix]),
        ("different_region_suffix", [p for p in seq if not p.suffix]),
        ("stage_PT", [p for p in seq if p.name.startswith("PT")]),
        ("stage_UT", [p for p in seq if p.name.startswith("UT")]),
        ("group_II", [p for p in seq if p.sheet[2] == 2]),
        ("group_III", [p for p in seq if p.sheet[2] == 3]),
        ("retain_historical_entry_keys", pairs(extra, "EE")),
        ("pair_weight", seq),
        ("unit_variance", seq),
        ("target_site_weight", seq),
    ]
    for k in BUDGETS:
        bought = optimize(k, fitted).risk(fitted) < local(k)
        for key, sub in subsets + [("all_eligible_for_k", pairs(d, "EE", k + 1))]:
            if key == "target_site_weight":
                ratio = directional_risks(sub, d, k, fitted)
            elif not sub:
                ratio = "NA"
            else:
                mode = {"pair_weight": "pair", "unit_variance": "unit"}.get(key, "main")
                rho = coefficient(sub, mode)
                ratio = optimize(k, fitted).risk(rho) / local(k)
            yield dict(
                contrast=key,
                k=k,
                years=len({p.year for p in sub}),
                pairs=len(sub),
                mixed_ratio=ratio,
                policy_ratio=ratio if bought or not sub else Q(1),
            )


def deletion(seq, fitted):
    for name, keys in (
        ("year", sorted(set(p.year for p in seq))),
        ("site", sorted(set(s for p in seq for s in p.nodes))),
    ):
        values = []
        coverage = []
        for key in keys:
            sub = [p for p in seq if (p.year != key if name == "year" else key not in p.nodes)]
            assert sub
            values.append(coefficient(sub))
            coverage.append(len(sub))
        for k in BUDGETS:
            action = optimize(k, fitted)
            ratios = [action.risk(z) / local(k) for z in values]
            yield dict(
                unit=name,
                k=k,
                omissions=len(keys),
                min_remaining=min(coverage),
                max_remaining=max(coverage),
                below=sum(t < 1 for t in ratios),
                at=sum(t == 1 for t in ratios),
                above=sum(t > 1 for t in ratios),
                min_ratio=min(ratios),
                max_ratio=max(ratios),
            )


def partial_local(x, common, k):
    """Earlier roles used the intersection. Here other local entries can be sampled as well."""
    n = len(x)
    v = n - 1
    S = sum(x.values())
    SS = sum(a * a for a in x.values())
    total = 0
    for key in common:
        y = x[key]
        w = S - y
        total += (v * y - w) ** 2 * k * (v - 1) + ((SS - y * y) * v - w * w) * (v - k)
    return Q(total, len(common) * v * v * k * (v - 1))


def expanded(d, fitted):
    # Ordered directions make even the fallback denominator explicit.
    rows = []
    for sheet, sites in sorted(d.items()):
        nodes = sorted(s for s in sites if group(s) == "E")
        for a, b in permutations(nodes, 2):
            left, right = sites[a], sites[b]
            if len(left) < 16:
                continue
            keys = sorted(left.keys() & right.keys())
            v = moments(list(left.values()), list(left.values()))[0]
            if len(keys) >= 16:
                x = [left[i] for i in keys]
                y = [right[i] for i in keys]
                A = moments(x, x)[0]
                B = moments(y, y)[0]
                C = moments(x, y)[1]
            else:
                A = B = C = Q(0)
            rows.append((sheet, left, keys, v, A, B, C))
    weights = hierarchy(rows, lambda t: t[0][0], lambda t: t[0])
    assert sum(weights) == 1
    for k in BUDGETS:
        T = optimize(k, fitted)
        base = cov = mix = common = full = Q(0)
        for (sheet, L, keys, v, A, B, C), w in zip(rows, weights):
            base += w * local(k) * v
            if len(keys) < 16:
                continue
            chance = w * Q(len(keys), len(L))
            cov += chance
            full += chance * partial_local(L, keys, k)
            common += chance * local(k) * A
            mix += chance * (
                A * (1 + T.m * T.a * T.a + (T.n - T.m) * T.u * T.u)
                + B * T.b * T.b * local(T.m)
                - T.z * C
            )
        assert 0 < cov <= 1 and 0 < full <= base
        total = 1 + (mix - full) / base
        bought = T.risk(fitted) < local(k)
        yield dict(
            k=k,
            ordered_pairs=len(rows),
            matched_pairs=sum(len(r[2]) >= 16 for r in rows),
            target_coverage=cov,
            common_ratio=mix / common,
            restricted_local_ratio=common / full,
            available_ratio=mix / full,
            covered_loss_share=full / base,
            standardized_mix_change=(mix - common) / base,
            local_frame_change=(common - full) / base,
            overall_mixed_ratio=total,
            overall_policy_ratio=total if bought else Q(1),
        )


def process(file):
    data = raw(file)
    fitted, training, cal = train(data)
    assert (HERE / "calibration.csv").read_text() == cal
    yield "calibration.csv", cal
    old, q0 = make(data, "old")
    late, q1 = make(data, "late")
    extra, _ = make(data, "all_late")
    yield (
        "filter.csv",
        csv_text(
            [
                dict(
                    period=key,
                    **{k: z[k] for k in ("input", "check", "combined", "historical", "eligible")},
                )
                for key, z in (("1989-2004", q0), ("2005-2019", q1))
            ]
        ),
    )
    rows = []
    roster = []
    for key, d in (("early", old), ("late", late)):
        for r in ("WW", "EW", "EE"):
            seq = pairs(d, r)
            s = support(seq, d, training)
            if key == "late":
                assert (
                    s["years_in_calibration"]
                    == s["entry_in_calibration"]
                    == s["links_in_calibration"]
                    == 0
                )
            if r == "EE":
                assert s["sites_in_calibration"] == 0
            token = key + "_" + r
            roster.append(dict(cohort=token, **s))
            test = coefficient(seq)
            if token == "early_WW":
                assert fitted == test
            for k in BUDGETS:
                rows.append(dict(cohort=token, **points(test, k, fitted)))
            if token == "late_EE":
                primary = seq
    yield "support.csv", csv_text(roster)
    yield "evaluation.csv", csv_text(rows)
    years = []
    for year in range(2005, 2020):
        sub = [p for p in primary if p.year == year]
        if not sub:
            continue
        r = coefficient(sub)
        for k in BUDGETS:
            metrics = points(r, k, fitted)
            years.append(
                dict(
                    year=year,
                    pairs=len(sub),
                    rho=r,
                    k=k,
                    mixed_ratio=metrics["mixed_ratio"],
                    policy_ratio=metrics["policy_ratio"],
                )
            )
    yield "years.csv", csv_text(years)
    yield "sensitivity.csv", csv_text(sensitivity(primary, late, extra, fitted))
    yield "deletion.csv", csv_text(deletion(primary, fitted))
    yield "expanded.csv", csv_text(expanded(late, fitted))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, help="Create aggregate tables in a new directory")
    args = parser.parse_args()
    if args.out is not None:
        args.out.mkdir()
    for name, contents in process(args.csv):
        if args.out is not None:
            with (args.out / name).open("x", encoding="utf-8", newline="") as stream:
                stream.write(contents)
        else:
            assert (HERE / name).read_text() == contents, name
        print(name, len(contents.splitlines()) - 1, "computed", flush=True)
