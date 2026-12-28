"""Build an offline report using the verified aggregate tables and Typst's bundled fonts."""

import argparse
import datetime
import hashlib
import re
from pathlib import Path

import typst

import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TITLE = "When is a matched result from another site worth reading? A fixed-budget test on North American soybean trial means"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", default="2026-12-28")
    parser.add_argument("--doi", default="")
    parser.add_argument("--revision", default="")
    parser.add_argument("--repository", default="")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    dt = datetime.date.fromisoformat(args.date)
    if not __debug__:
        raise SystemExit("Assertions required")
    if args.draft:
        if args.doi or args.revision or args.repository:
            parser.error("Draft mode does not take release identifiers")
    else:
        if not re.fullmatch(r"10\.5281/zenodo\.[0-9]+", args.doi):
            parser.error("Supply the bare Zenodo record DOI or request --draft")
        if not re.fullmatch(r"[a-f0-9]{40}", args.revision):
            parser.error("Supply a 40-character commit identifier")
        if not re.fullmatch(
            r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository
        ):
            parser.error("Supply the repository URL without a trailing slash")
    subprocess.run([sys.executable, "-IB", str(ROOT / "checks/verify.py")], check=True)
    pdf, warnings = typst.compile_with_warnings(
        str(ROOT / "report" / "main.typ"),
        root=str(ROOT),
        ignore_system_fonts=True,
        timestamp=int(
            datetime.datetime(
                dt.year, dt.month, dt.day, tzinfo=datetime.UTC
            ).timestamp()
        ),
        sys_inputs=dict(
            title=TITLE,
            day=dt.isoformat(),
            doi=args.doi,
            revision=args.revision,
            repository=args.repository,
        ),
    )
    if warnings:
        raise ValueError([w.diagnostic for w in warnings])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.exists():
        if args.out.read_bytes() != pdf:
            raise FileExistsError(
                "Use a fresh destination to preserve the existing PDF"
            )
    else:
        with args.out.open("xb") as out:
            out.write(pdf)
    print(hashlib.sha256(pdf).hexdigest(), args.out.name, len(pdf))


if __name__ == "__main__":
    main()
