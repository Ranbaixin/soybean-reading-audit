# Reproduction guide

A clean Linux checkout with CPython 3.12 or 3.14, a POSIX shell and GNU sha256sum is sufficient for all numerical checks. All calculations are deterministic. Run commands from the repository root with assertions enabled.

## Offline checks

    sh reproduce.sh

The first check verifies the file manifest and regenerates the comparison graphic in memory. The second evaluates the integer thresholds and the endpoint solution for uncertain moments. The third constructs the upper and lower bounds for lotteries and for fixed allocations. The final verifier checks the saved certificates by a different calculation. It reads only aggregate files.

The two checksums in `analysis/stages.csv` for the original method note and fit code refer to the original local versions. Their public copies use positions of the sorted administrative suffixes. The other six stage digests match byte for byte. Every released file is covered by `SHA256SUMS` except the manifest itself. No input or external account is required.

## From the published table

Review [sources and permissions](analysis/SOURCES.md) before downloading data. Follow [the download instructions](analysis/README.md), keeping the CSV outside the project or in a local ignored directory. For example, after obtaining the table separately, run

    sh reproduce.sh --input /path/to/trials.csv

The expected input SHA-256 is `265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997`. Stop if the upstream version changes. The program checks the digest before using the table. The analysis regenerates 15 summary tables, fits the historical action again and checks the matched roster calculations, normal equations, deletion and weight bounds. It does not alter the source table.

The supplementary policies use the finite decimal moments from the public summaries. They test a specified set of uncertainty intervals once the original results were known. See [the mathematical argument](checks/DECISIONS.md). The paper labels these comparisons separately.

## Rebuild the report

The text, graphics and tables are typeset locally with Typst's bundled fonts. In a fresh checkout at the cited release revision, the following commands build the PDF in a private working directory. The first two commands install the pinned Python binding. They are unnecessary for numerical verification.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-report.txt
    .venv/bin/python -IB report/render.py --date 2026-12-28 \
      --doi 10.5281/zenodo.25702521 --repository https://github.com/Ranbaixin/soybean-reading-audit \
      --revision "$(git rev-parse HEAD)" --out .local/report.pdf

Use `--draft` in place of the DOI, repository and revision arguments if the checkout has been modified. The script refuses to replace an existing PDF with different bytes. Use a fresh output path when experimenting. There is no CI upload or background process.

