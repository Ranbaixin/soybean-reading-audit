# SPDX-License-Identifier: Apache-2.0
"""Independent numerical replay. Uses no imports from the study implementation."""

import csv
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = "265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997"
K = (3, 5, 9, 15)
if not __debug__:
    raise RuntimeError("Assertions must be enabled")
checks = 0
largest = 0


def near(a, b):
    global largest, checks
    a = float(a)
    b = float(b)
    assert math.isfinite(a) and math.isfinite(b)
    gap = abs(a - b) / max(1, abs(a), abs(b))
    assert gap < 1e-9, (a, b)
    checks += 1
    largest = max(largest, gap)


def table(name):
    with (ROOT / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def input_blocks(filename):
    assert sha256(filename.read_bytes()).hexdigest() == PIN
    with filename.open() as f:
        rows = list(csv.DictReader(f))

    codes = sorted(set(t["location"].split("_")[-1] for t in rows))
    assert len(codes) == 12
    def east(s):
        return codes.index(s.split("_")[-1]) + 1 in (2,3,5,9,10)

    old = {r["G"] for r in rows if r["year"] < "2005" and not east(r["location"])}
    assert len(old) == 2241
    d = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if ";" in r["trial"] or r["check"] != "no":
            continue
        if r["year"] >= "2005" and r["G"] in old:
            continue
        y = int(r["year"])
        k = (y, r["maturity_group"], r["trial"])
        s = r["location"]
        region = "E" if east(s) else "W"
        d[k][region, s][r["G"]] = float(r["eBLUE"])
    return d


def contrasts(x, y):
    """Across all pairs of distinct identities, work with differences of reported values."""
    n = len(x)
    xx = xy = yy = 0
    for i, j in combinations(range(n), 2):
        a = x[i] - x[j]
        b = y[i] - y[j]
        xx += a * a
        xy += a * b
        yy += b * b
    return tuple(t / (n * (n - 1)) for t in [xx, xy, yy])


def fit_table(d):
    panels = defaultdict(list)
    for sheet, nodes in d.items():
        for x, y in combinations(sorted(nodes), 2):
            a = nodes[x]
            b = nodes[y]
            shared = sorted(a.keys() & b.keys())
            if len(shared) < 16:
                continue
            cohort = ("early_" if sheet[0] < 2005 else "late_") + x[0] + y[0]
            A, B, C = contrasts([a[i] for i in shared], [b[i] for i in shared])
            panels[cohort].append((sheet, x, y, A, B, C))
    return panels


def average(rows, loss):
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        grouped[r[0][0]][r[0]].append(loss(r))
    return math.fsum(
        math.fsum(math.fsum(x) / len(x) for x in stages.values()) / len(stages)
        for stages in grouped.values()
    ) / len(grouped)


def gauss(matrix):
    # Small independent solve of the constrained least-squares stationarity equations.
    for col in range(len(matrix)):
        best = max(range(col, len(matrix)), key=lambda i: abs(matrix[i][col]))
        matrix[col], matrix[best] = matrix[best], matrix[col]
        pivot = matrix[col][col]
        assert abs(pivot) > 1e-12
        base = matrix[col] = [a / pivot for a in matrix[col]]
        for i, v in enumerate(matrix):
            if i != col and v[col] != 0:
                matrix[i] = [b - v[col] * a for a, b in zip(base, v)]
    return [r[-1] for r in matrix]


@lru_cache(None)
def solved(n, m, r, h):
    """Weights of every observed role without assuming that matched roles are optimal."""
    k = n + m + 1
    # local peer slots 0..n-1, then remote peers 0..m-1, then remote target.
    eq = [[0.0] * (k + 3) for _ in range(k + 2)]
    for i in range(k):
        eq[i][i] = 1.0
        code = k + (i >= n)
        eq[i][code] = eq[code][i] = 1.0
    eq[k][-1] = 1.0
    eq[k - 1][-1] = h
    for j in range(r):
        eq[j][n + j] = eq[n + j][j] = h
    w = gauss(eq)[:k]
    near(sum(w[:n]), 1)
    near(sum(w[n:]), 0)
    risk = 1 + sum(a * a for a in w) + 2 * h * (sum(w[j] * w[n + j] for j in range(r)) - w[-1])
    return risk, w


@lru_cache(None)
def optimum(k, h):
    """Consider every count split, including remote-heavy and partial overlap."""
    choices = []
    for n in range(1, k):
        m = k - 1 - n
        all_r = [solved(n, m, r, h)[0] for r in range(min(n, m) + 1)]
        near(min(all_r), all_r[-1])
        if n >= m >= 1:
            choices.append((all_r[-1], n, m))
        if n < m:
            near(all_r[-1], (1 - h * h) * (1 + 1 / n))
    result = min(choices)
    for n in range(1, k):
        m = k - 1 - n
        assert solved(n, m, min(n, m), h)[0] >= min(1 + 1 / k, result[0]) - 1e-10
    threshold = 4 / (k * k + 3)
    if abs(threshold - h * h) > 1e-10:
        assert (result[0] < 1 + 1 / k) == (h * h > threshold)
    return result


def roles(n, m, w, scenario):
    """Error coefficients on distinct roles. Column zero is always the hidden local target."""
    k = n + m + 1
    x = [1.0] + [-a for a in w[:n]] + [0.0] * (m + 1)
    y = [0.0] * (k + 1)
    y[0 if scenario == "matched" else k] = -w[-1]
    for j, val in enumerate(w[n:-1]):
        y[j + 1 + (n if scenario == "disjoint" else 0)] = -val
    near(sum(x), 0)
    near(sum(y), 0)
    return x, y


def evaluate(v, xyz):
    x, y = v
    a, c, b = xyz
    return sum(u * u * a + 2 * u * t * c + t * t * b for u, t in zip(x, y))


def direct_check(d, panels, plans):
    """Use pairwise-balanced permutations on every prime-sized test roster."""
    total = 0
    selected = 0
    for q, x, y, A, B, C in panels["late_EE"]:
        a = d[q][x]
        b = d[q][y]
        keys = sorted(a.keys() & b.keys())
        n = len(keys)
        if any(n % j == 0 for j in range(2, n)):
            continue
        selected += 1
        first = [a[i] for i in keys]
        second = [b[i] for i in keys]
        orders = [[(j * s + t) % n for j in range(n)] for t in range(n) for s in range(1, n)]
        assert len({(L[0], L[1]) for L in orders}) == n * (n - 1)
        for v in plans.values():
            x0, y0 = v
            # Control calculations use the reports directly under each reordering.
            terms = [(j, z1, z2) for j, (z1, z2) in enumerate(zip(x0, y0)) if z1 or z2]
            avg = math.fsum(
                sum(r * first[L[j]] + t * second[L[j]] for j, r, t in terms) ** 2 for L in orders
            ) / len(orders)
            near(avg, evaluate(v, (A, B, C)))
            total += len(orders)
    print("Directly evaluated", total, "squared errors on", selected, "prime-sized paired rosters")
    assert selected == 92


def reproduce(d, panels):
    metrics = {}
    for key, rows in panels.items():
        A = average(rows, lambda r: (r[3] + r[5]) / 2)
        C = average(rows, lambda r: r[4])
        metrics[key] = C / A
        proof = next(row for row in table("support") if row["cohort"] == key)
        assert len(rows) == int(proof["pairs"])
    h = metrics["early_WW"]
    plans = {}
    for r in table("calibration"):
        k = int(r["k"])
        risk, n, m = optimum(k, h)
        assert (n, m) == (int(r["n"]), int(r["m"]))
        near(risk / (1 + 1 / k), r["ratio"])
        near(h, r["rho"])
        w = solved(n, m, m, h)[1]
        near(w[-1], r["b"])
        near(w[0], r["a"])
        if n > m:
            near(w[m], r["u"])
        for mode in ("matched", "substitute", "disjoint"):
            plans[k, mode] = roles(n, m, w, mode)
        plans[k, "local"] = ([1.0] + [-1 / k] * k, [0.0] * (k + 1))
    for r in table("evaluation"):
        k = int(r["k"])
        rho = metrics[r["cohort"]]
        near(rho, r["rho"])
        local = 1 + 1 / k
        for scenario, col in (
            ("matched", "mixed_ratio"),
            ("substitute", "substituted_ratio"),
            ("disjoint", "disjoint_ratio"),
        ):
            near(evaluate(plans[k, scenario], (1, rho, 1)) / local, r[col])
        predicted = min(1, optimum(k, rho)[0] / local)
        near(predicted, r["hindsight_ratio"])
    for r in table("frontier"):
        k = int(r["k"])
        rho = metrics["late_" + r["region"]]
        _, n, m = optimum(k, h)
        v = roles(n, m, solved(n, m, m, h)[1], "matched")
        near(evaluate(v, (1, rho, 1)) / (1 + 1 / k), r["mixed_ratio"])
        near(min(1, optimum(k, rho)[0] / (1 + 1 / k)), r["oracle_ratio"])
    return plans


def oriented(row, k, plans):
    a, b, c = row[3:]

    def point(m):
        return tuple(evaluate(plans[k, name], m) for name in ("local", "matched"))

    return point((a, b, c)), point((c, b, a))


def weighting(panels, plans):
    for r in table("roles"):
        region, mode, k = r["region"], r["weighting"], int(r["k"])
        rows = panels["late_" + region]
        pairs = [(row[0], row[1], row[2], *oriented(row, k, plans)) for row in rows]

        def expected(index, mode=mode, pairs=pairs):
            if mode in ("E_target", "W_target"):
                return average(pairs, lambda x: x[3 + (mode == "W_target")][index])

            def symmetrical(x):
                return (x[3][index] + x[4][index]) / 2

            if mode == "main":
                return average(pairs, symmetrical)
            if mode == "pairs":
                return sum(symmetrical(x) for x in pairs) / len(pairs)
            by_site = defaultdict(list)
            for row in pairs:
                for j in (1, 2):
                    by_site[row[j]].append(
                        symmetrical(row) if mode == "fair_after_site" else row[j + 2][index]
                    )
            return sum(sum(y) / len(y) for y in by_site.values()) / len(by_site)

        near(expected(1) / expected(0), r["mixed_ratio"])
    for r in table("orientation"):
        region, k = r["region"], int(r["k"])
        grouped = []
        for x in panels["late_" + region]:
            (a, b), (c, d) = oriented(x, k, plans)
            grouped.append((x[0], (a + c) / 2, min(b - a, d - c), max(b - a, d - c)))
        base = average(grouped, lambda x: x[1])
        lower = average(grouped, lambda x: x[2]) / base
        upper = average(grouped, lambda x: x[3]) / base
        near(lower, r["min_change"])
        near(upper, r["max_change"])
        if lower * upper < 0:
            near(abs(lower + upper) / (2 * (upper - lower)), r["first_possible_tie"])
        else:
            assert r["first_possible_tie"] == "NA"
    primary = panels["late_EE"]

    def aggregate(rows, k):
        a = average(rows, lambda x: (x[3] + x[5]) / 2)
        b = average(rows, lambda x: x[4])
        return evaluate(plans[k, "matched"], (a, b, a)) / (a * (1 + 1 / k))

    for r in table("years"):
        subset = [x for x in primary if x[0][0] == int(r["year"])]
        near(aggregate(subset, int(r["k"])), r["mixed_ratio"])
    for r in table("deletion"):
        if r["unit"] == "year":
            subsets = [[x for x in primary if x[0][0] != u] for u in {x[0][0] for x in primary}]
        else:
            subsets = [
                [x for x in primary if u not in x[1:3]]
                for u in {s for x in primary for s in x[1:3]}
            ]
        ratios = [aggregate(sub, int(r["k"])) for sub in subsets]
        near(max(ratios), r["max_ratio"])
        near(min(ratios), r["min_ratio"])
        assert sum(y < 1 for y in ratios) == int(r["below"])


def broader(d, plans):
    # Inclusion probabilities for individual draws and for two different peers.
    for r in table("expanded"):
        ordered = []
        k = int(r["k"])
        for sheet, nodes in d.items():
            if sheet[0] < 2005:
                continue
            for a in nodes:
                if a[0] != "E" or len(nodes[a]) < 16:
                    continue
                x = nodes[a]
                n = len(x) - 1
                local = {}
                for i in x:
                    residuals = [x[i] - x[j] for j in x if j != i]
                    sq = sum(z * z for z in residuals)
                    cross = sum(z * w for z, w in combinations(residuals, 2))
                    local[i] = (k / n * sq + 2 * k * (k - 1) / (n * (n - 1)) * cross) / (k * k)
                for b in nodes:
                    if b == a or b[0] != "E":
                        continue
                    y = nodes[b]
                    shared = x.keys() & y.keys()
                    if len(shared) >= 16:
                        order = sorted(shared)
                        work = contrasts([x[t] for t in order], [y[t] for t in order])
                        alt = evaluate(plans[k, "matched"], work)
                        cov = len(order) / len(x)
                        cost = cov * alt + sum(local[t] for t in x.keys() - shared) / len(x)
                    else:
                        cost = sum(local.values()) / len(x)
                        cov = 0
                    ordered.append((sheet, cov, cost, sum(local.values()) / len(x)))
        near(average(ordered, lambda z: z[1]), r["target_coverage"])
        near(
            average(ordered, lambda z: z[2]) / average(ordered, lambda z: z[3]),
            r["overall_mixed_ratio"],
        )


def stress(panels, plans):
    # Direct float reweighting in a different order, using the pairwise-difference loss.
    rows = panels["late_EE"]
    years = sorted({r[0][0] for r in rows})
    sites = sorted({s for r in rows for s in r[1:3]})
    rosters = defaultdict(set)
    freq = Counter()
    for r in rows:
        rosters[r[0][0]].add(r[0])
        freq[r[0]] += 1
    for k in K:

        def change(r, k=k):
            x, y = oriented(r, k, plans)
            return (x[1] - x[0] + y[1] - y[0]) / 2

        primary = average(rows, change)
        pieces = []
        for r in rows:
            y = r[0][0]
            delta = change(r) / (len(rosters[y]) * freq[r[0]])
            pieces.append(
                (
                    years.index(y),
                    sites.index(r[1]),
                    sites.index(r[2]),
                    delta if primary > 0 else -delta,
                )
            )

        def can_flip(mode, limit, pieces=pieces):
            for mask in range(1 if mode == "years" else 2 ** len(sites)):
                factors = [limit if mask & (1 << j) else 1 for j in range(len(sites))]
                cost = [0.0] * len(years)
                for t, i, j, v in pieces:
                    cost[t] += v * factors[i] * factors[j]
                minimum = math.fsum(v if mode == "sites" or v >= 0 else v * limit for v in cost)
                if minimum < 0:
                    return True
            return False

        for r in table("shared"):
            if int(r["k"]) != k:
                continue
            assert not can_flip(r["blocks"], float(r["strictly_above"]))
            if r["at_most"] != "NA":
                assert can_flip(r["blocks"], float(r["at_most"]))
        sub = next(r for r in table("cross-deletion") if int(r["k"]) == k)
        ratios = []
        for year in years:
            for site in sites:
                w = [r for r in rows if r[0][0] != year and site not in r[1:3]]
                base = average(w, lambda r, k=k: (r[3] + r[5]) * (1 + 1 / k) / 2)
                ratios.append(1 + average(w, change) / base)
        near(min(ratios), sub["min_ratio"])
        near(max(ratios), sub["max_ratio"])
        assert int(sub["gains"]) == sum(v < 1 for v in ratios)
    print("All shared-weight sign brackets and joint deletions checked")


def recalibrate(panels):
    src = panels["early_WW"]

    def correlation(rows):
        return average(rows, lambda r: r[4]) / average(rows, lambda r: (r[3] + r[5]) / 2)

    for unit in ("year", "site"):
        if unit == "year":
            old = [correlation([x for x in src if x[0][0] != u]) for u in {x[0][0] for x in src}]
        else:
            old = [
                correlation([x for x in src if u not in x[1:3]])
                for u in {s for x in src for s in x[1:3]}
            ]
        for ref in table("refit"):
            if ref["unit"] != unit:
                continue
            k = int(ref["k"])
            rho = correlation(panels["late_" + ref["test"]])
            rates = []
            for h in old:
                value, n, m = optimum(k, h)
                if value >= 1 + 1 / k:
                    rates.append(1.0)
                    continue
                role = roles(n, m, solved(n, m, m, h)[1], "matched")
                rates.append(evaluate(role, (1, rho, 1)) / (1 + 1 / k))
            near(min(rates), ref["min_ratio"])
            near(max(rates), ref["max_ratio"])
            near(sum(v < 1 for v in rates), ref["gains"])


def overlap(d, panels):
    # Rebuild marginal weights directly by choosing the target first.
    coverage = {}
    for tag, rows in panels.items():
        by_year = defaultdict(lambda: defaultdict(list))
        for r in rows:
            by_year[r[0][0]][r[0]].append(r)
        overlap = {n: set() for n in ("years", "sites", "sheets", "cell", "entry", "links")}
        m = []
        masses = {n: (Counter(), Counter()) for n in ("year", "site", "site_pair", "site_year")}
        for y, sheets in by_year.items():
            for sheet, edges in sheets.items():
                for z, a, b, A, _, B in edges:
                    assert z == sheet
                    shared = d[z][a].keys() & d[z][b].keys()
                    m.append(len(shared))
                    overlap["years"].add(y)
                    overlap["sheets"].add(sheet)
                    overlap["entry"].update(shared)
                    p = 1 / (2 * len(by_year) * len(sheets) * len(edges))
                    for target, variance in ((a, A), (b, B)):
                        overlap["sites"].add(target)
                        overlap["cell"].add((target, y))
                        overlap["links"].update((target, y, u) for u in shared)
                        for code, k in zip(masses, [y, target, (a, b), (target, y)]):
                            f, g = masses[code]
                            f[k] += p
                            g[k] += p * variance
        coverage[tag] = overlap
        support = next(r for r in table("support") if r["cohort"] == tag)
        assert int(support["matched_repetitions"]) == sum(m)
        for r in table("concentration"):
            if r["cohort"] != tag:
                continue
            freq, loss = masses[r["block"]]
            if tag == "late_EE" and r["block"] == "site":
                assert max(freq, key=freq.get) == max(loss, key=loss.get)
            assert len(freq) == int(r["groups"]) == len(loss)
            assert int(r["min_roster"]) == min(m) and int(r["max_roster"]) == max(m)
            for vals, maxvar, convar in [
                (freq, "draw_max", "draws_inverse_hhi"),
                (loss, "local_mse_max", "local_mse_inverse_hhi"),
            ]:
                weights = [v / math.fsum(vals.values()) for v in vals.values()]
                near(max(weights), r[maxvar])
                near(1 / math.fsum(u * u for u in weights), r[convar])
    for r in table("support"):
        obs = coverage[r["cohort"]]
        for col, eligible in obs.items():
            assert int(r[col]) == len(eligible)
            assert int(r[col + "_in_calibration"]) == len(eligible & coverage["early_WW"][col])
    print("Distinct links, overlap and concentration checked in all six panels")


if __name__ == "__main__":
    d = input_blocks(Path(sys.argv[1]))
    panels = fit_table(d)
    overlap(d, panels)
    plans = reproduce(d, panels)
    direct_check(d, panels, plans)
    weighting(panels, plans)
    broader(d, plans)
    stress(panels, plans)
    recalibrate(panels)
    for k in range(3, 16):
        for h in (-0.9, -0.25, 0, 0.25, 0.9, math.sqrt(4 / (k * k + 3))):
            optimum(k, h)
    print(
        "Checked",
        solved.cache_info().currsize,
        "linear systems and",
        checks,
        "scalar contrasts. Maximum scaled error",
        format(largest, ".3g"),
    )
