# SPDX-License-Identifier: Apache-2.0
"""Finite roster moments and the two-site allocation rules. No raw records are written."""

import csv
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
HERE = Path(__file__).resolve().parent
PIN = "265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997"
EAST = set()
BUDGETS = (3, 5, 9, 15)
SCALE = 10**13


def group(site):
    return "E" if site.rsplit("_", 1)[-1] in EAST else "W"


def raw(source):
    data = source.read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("The public CSV has changed")
    rows = list(csv.DictReader(io.StringIO(data.decode())))
    suffixes = sorted({r["location"].rsplit("_", 1)[-1] for r in rows})
    assert len(suffixes) == 12
    EAST.update(suffixes[i] for i in (1, 2, 4, 8, 9))
    assert len(rows) == 39006
    assert len({(row["location"], row["year"], row["G"]) for row in rows}) == len(rows)
    assert len({row["location"] for row in rows}) == 63
    assert len({(row["location"], row["year"]) for row in rows}) == 591
    assert len({row["G"] for row in rows}) == 4257
    return rows


def make(rows, when="train"):
    """Filter before conversion so training reads no numerical held-out outcomes."""
    assert when in ("train", "old", "late", "all_late")
    history = {r["G"] for r in rows if int(r["year"]) <= 2004 and group(r["location"]) == "W"}
    d = defaultdict(lambda: defaultdict(dict))
    counts = Counter()
    for r in rows:
        year = int(r["year"])
        site = r["location"]
        trial = r["trial"]
        entry = r["G"]
        if when == "train" and group(site) != "W":
            continue
        if (when in ("train", "old")) != (year <= 2004):
            continue
        counts["input"] += 1
        if r["check"] == "yes":
            counts["check"] += 1
            continue
        if ";" in trial:
            counts["combined"] += 1
            continue
        assert r["check"] == "no" and trial[:2] in ("PT", "UT")
        if entry in history and when == "late":
            counts["historical"] += 1
            continue
        key = (year, trial, int(r["maturity_group"]))
        y = Decimal(r["eBLUE"]) * SCALE
        assert int(y) == y and entry not in d[key][site]
        d[key][site][entry] = int(y)
        counts["eligible"] += 1
    assert counts["input"] == sum(
        counts[k] for k in ("check", "combined", "historical", "eligible")
    )
    return d, counts


def moments(x, y):
    """Paired average sample variance and covariance. Units are scaled and never exported."""
    m = len(x)
    sx = sum(x)
    sy = sum(y)
    assert m == len(y) >= 2
    numerator = m * sum(a * a + b * b for a, b in zip(x, y)) - sx * sx - sy * sy
    cross = m * sum(a * b for a, b in zip(x, y)) - sx * sy
    return Q(numerator, 2 * m * (m - 1)), Q(cross, m * (m - 1))


@dataclass(frozen=True)
class Pair:
    sheet: tuple
    left: str
    right: str
    matched: int
    identical: bool
    v: Q
    c: Q

    @property
    def region(self):
        return "".join(sorted([group(self.left), group(self.right)]))

    @property
    def year(self):
        return self.sheet[0]

    @property
    def name(self):
        return self.sheet[1]

    @property
    def suffix(self):
        return self.left.split("_")[-1] == self.right.split("_")[-1]

    @property
    def nodes(self):
        return (self.left, self.right)


def pairs(d, region, atleast=16):
    out = []
    for sheet, sites in sorted(d.items()):
        for left, right in combinations(sorted(sites), 2):
            if "".join(sorted([group(left), group(right)])) != region:
                continue
            a, b = sites[left], sites[right]
            shared = a.keys() & b.keys()
            if len(shared) < atleast:
                continue
            idlist = sorted(shared)
            v, c = moments([a[t] for t in idlist], [b[t] for t in idlist])
            assert v > 0 and abs(c) <= v
            out.append(Pair(sheet, left, right, len(shared), a.keys() == b.keys(), v, c))
    return out


def hierarchy(seq, year=lambda z: z.sheet[0], sheet=lambda z: z.sheet):
    n = Counter(sheet(t) for t in seq)
    years = defaultdict(set)
    for t in seq:
        years[year(t)].add(sheet(t))
    return [Q(1, len(years) * len(years[year(t)]) * n[sheet(t)]) for t in seq]


def coefficient(seq, weight="main"):
    if weight == "main":
        w = hierarchy(seq)
    elif weight == "pair":
        w = [Q(1, len(seq))] * len(seq)
    elif weight == "site":
        occurrences = Counter(site for p in seq for site in p.nodes)
        w = [sum(Q(1, len(occurrences) * occurrences[s]) for s in p.nodes) for p in seq]
    elif weight == "unit":
        return sum(a * p.c / p.v for a, p in zip(hierarchy(seq), seq))
    else:
        raise ValueError(weight)
    assert sum(w) == 1
    v = sum(a * p.v for a, p in zip(w, seq))
    c = sum(a * p.c for a, p in zip(w, seq))
    return c / v


@dataclass(frozen=True)
class Plan:
    k: int
    m: int
    a: Q
    u: Q
    b: Q

    @property
    def n(self):
        return self.k - 1 - self.m

    @property
    def x(self):
        return (
            1 + self.m * self.a**2 + (self.n - self.m) * self.u**2 + self.b**2 * (1 + Q(1, self.m))
        )

    @property
    def z(self):
        return 2 * self.b * (1 + self.a)

    def risk(self, h, control="matched"):
        slope = {"matched": self.z, "substitute": 2 * self.b * self.a, "disjoint": Q(0)}[control]
        return self.x - slope * h


def local(k):
    return 1 + Q(1, k)


def design(k, m, h):
    """Optimal plan with m matched peers out of k reads, including one query of the remote target."""
    n = k - m - 1
    assert n >= m >= 1 and abs(h) < 1
    b = h * m * (n + 1) / (n * (m + 1) - h * h * (n - m))
    u = (1 - h * b) / n
    a = u + h * b / m
    action = Plan(k, m, a, u, b)
    assert m * a + (n - m) * u == 1
    assert action.risk(h) == (1 - h * h) / (1 - Q(1, n + 1) * (1 - h * h) - h * h / (m + 1))
    return action


def paired(k, h):
    m = (k - 1) // 2
    action = design(k, m, h)
    assert action.n == m and action.b == h
    return action


def optimize(k, h):
    choices = [design(k, m, h) for m in range(1, (k - 1) // 2 + 1)]
    best = min(choices, key=lambda p: (p.risk(h), p.m))
    assert (best.risk(h) < local(k)) == (h * h * (k * k + 3) > 4)
    return best


def fmt(q):
    if isinstance(q, str):
        return q
    if isinstance(q, int):
        return q
    return format(float(q), ".12g")


def csv_text(rows):
    rows = list(rows)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(rows[0].keys())
    for r in rows:
        assert list(r) == list(rows[0])
        w.writerow([fmt(v) for v in r.values()])
    return out.getvalue()


def features(seq, d):
    sites = {s for p in seq for s in p.nodes}
    entry = set()
    cell = set()
    links = set()
    entries = 0
    for p in seq:
        block = d[p.sheet]
        match = block[p.left].keys() & block[p.right].keys()
        assert len(match) == p.matched
        entry.update(match)
        entries += len(match)
        for node in p.nodes:
            cell.add((p.year, node))
            links.update((p.year, node, i) for i in match)
    return dict(
        years={p.year for p in seq},
        sites=sites,
        sheets={p.sheet for p in seq},
        cell=cell,
        entry=entry,
        links=links,
    ), entries


def train(rows):
    d, counts = make(rows, "train")
    seq = pairs(d, "WW")
    h = coefficient(seq)
    sources, _ = features(seq, d)
    card = dict(
        groups=len(seq), years=len(sources["years"]), locations=len(sources["sites"]), rho=h
    )
    out = []
    for k in BUDGETS:
        frozen = optimize(k, h)
        buy = frozen.risk(h) < local(k)
        out.append(
            dict(
                **card,
                k=k,
                m=frozen.m,
                n=frozen.n,
                a=frozen.a,
                u=frozen.u,
                b=frozen.b,
                threshold=Q(4, k * k + 3),
                rho_squared=h * h,
                select="mixed" if buy else "local",
                ratio=frozen.risk(h) / local(k),
            )
        )
    return h, sources, csv_text(out)


if __name__ == "__main__":
    import sys

    h, sources, table = train(raw(Path(sys.argv[1])))
    print(table, end="")
