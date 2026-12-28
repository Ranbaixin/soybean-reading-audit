#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
p=${PYTHON:-python3}
sha256sum --quiet -c SHA256SUMS
if [ "$#" = 0 ]; then
    "$p" -IB analysis/run.py
elif [ "$#" = 2 ] && [ "$1" = "--input" ]; then
    "$p" -IB analysis/run.py --input "$2"
else
    echo "Expected no options or --input /path/to/trials.csv" >&2
    exit 2
fi
for test in interval regret fixed verify; do
    "$p" -IB "checks/$test.py"
done
sha256sum --quiet -c SHA256SUMS
