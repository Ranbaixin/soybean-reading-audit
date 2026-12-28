# SPDX-License-Identifier: Apache-2.0
"""Check the release offline. Add --input for the independent raw-input replay."""

import argparse
import csv
import hashlib
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997"


def table(name):
    with (HERE / (name + ".csv")).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def integrity():
    files = set()
    for line in (HERE / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        expected, name = line.split("  ", 1)
        assert Path(name).name == name and name not in files
        path = HERE / name
        assert not path.is_symlink() and digest(path) == expected, name
        files.add(name)
    rows = table("stages")
    for r in rows:
        assert r["file"] in files
        # Preserve the two time-stamped original hashes for the local research files.
        # SHA256SUMS above checks the distribution versions instead.
        if r["file"] not in ("core.py", "PLAN.md"):
            assert digest(HERE / r["file"]) == r["sha256"], r["file"]
    print(f"Integrity verified for {len(files)} files and {len(rows) - 2} identical stage digests. Two originals have location-neutral release copies.", flush=True)


def close(a, b):
    assert math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-10), (a, b)


def aggregates():
    fit = {int(x["k"]): x for x in table("calibration")}
    assert set(fit) == {3, 5, 9, 15}
    for k, t in fit.items():
        m = int(t["m"])
        n = int(t["n"])
        a, u, b, h = (float(t[x]) for x in ("a", "u", "b", "rho"))
        assert n + m + 1 == k and n >= m >= 1
        close(t["threshold"], 4 / (k * k + 3))
        close(t["rho_squared"], h * h)
        close(m * a + (n - m) * u, 1)
        assert (t["select"] == "mixed") == (h * h > 4 / (k * k + 3))
        close(
            (1 - h * h) / (1 - (1 - h * h) / (n + 1) - h * h / (m + 1)) / (1 + 1 / k), t["ratio"]
        )
    summary = {}
    for r in table("evaluation"):
        k = int(r["k"])
        t = fit[k]
        D = 1 + 1 / k
        m = int(t["m"])
        n = int(t["n"])
        a, u, b, h = (float(t[x]) for x in ("a", "u", "b", "rho"))
        c = float(r["rho"])
        p = 1 + m * a * a + (n - m) * u * u + b * b * (1 + 1 / m)
        z = 2 * b * (1 + a)
        close((p - D) / z, r["mixed_break_even"])
        close((p - z * c) / D, r["mixed_ratio"])
        close((p - 2 * b * a * c) / D, r["substituted_ratio"])
        close(p / D, r["disjoint_ratio"])
        cheap = 1 + h * h - 2 * h * c
        close(cheap, r["paired_vs_cheap"])
        close(cheap * (1 + 2 / (k - 1)) / D, r["matched_peers_ratio"])
        close(2 * (1 - c) * (1 + 2 / (k - 1)) / D, r["paired_unit_ratio"])
        assert r["policy"] == t["select"]
        close(r["policy_ratio"], 1 if t["select"] == "local" else r["mixed_ratio"])
        close(float(r["hindsight_ratio"]) + float(r["policy_regret"]), r["policy_ratio"])
        assert float(r["policy_regret"]) >= 0
        summary[r["cohort"], k] = r
    assert len(summary) == 24
    for r in table("frontier"):
        k = int(r["k"])
        close(float(r["threshold"]) ** 2, 4 / (k * k + 3))
        assert float(r["policy_ratio"]) + 1e-10 >= float(r["oracle_ratio"])
        if k in fit:
            row = summary["late_" + r["region"], k]
            for x in ("mixed_ratio", "policy_ratio"):
                close(row[x], r[x])
            close(row["hindsight_ratio"], r["oracle_ratio"])
    for r in table("cross-deletion"):
        assert sum(int(r[t]) for t in ["gains", "ties", "losses"]) == int(r["deletions"]) == 196
    for r in table("expanded"):
        close(
            1 + float(r["standardized_mix_change"]) + float(r["local_frame_change"]),
            r["overall_mixed_ratio"],
        )
        close(
            1 + float(r["covered_loss_share"]) * (float(r["available_ratio"]) - 1),
            r["overall_mixed_ratio"],
        )
    for r in table("shared"):
        if r["at_most"] != "NA":
            assert 0 < float(r["at_most"]) - float(r["strictly_above"]) < 0.001
    e = next(r for r in table("support") if r["cohort"] == "late_EE")
    assert all(int(e[n]) == 0 for n in e if n.endswith("_in_calibration"))
    print(
        "The published aggregates satisfy the allocation, control and support checks.", flush=True
    )


def replay(source):
    if digest(source) != PIN:
        raise SystemExit(
            "The input does not match the pinned SoyURT export. No calculations performed on it."
        )
    for script in ("study", "roles", "refit", "dependence", "concentration", "check"):
        print("Checking", script, flush=True)
        diff = script in {"refit", "concentration"}
        p = subprocess.run(
            [sys.executable, "-IB", str(HERE / (script + ".py")), str(source)],
            check=True,
            stdout=subprocess.PIPE if diff else None,
            text=True,
        )
        if diff:
            assert p.stdout == (HERE / (script + ".csv")).read_text(encoding="utf8")
    print("All 15 analysis tables reproduced. Independent numerical checks passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, help="Unmodified CSV from the endpoint in SOURCES.md")
    args = ap.parse_args()
    integrity()
    aggregates()
    plot = subprocess.run(
        [sys.executable, "-IB", str(HERE / "chart.py")],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    assert plot.stdout == (HERE / "comparison.html").read_text(encoding="utf8")
    print("The comparison graphic matches the public table.", flush=True)
    if args.input is not None:
        replay(args.input.resolve())
    else:
        print("No source file requested. Supply --input to repeat the analysis.")
