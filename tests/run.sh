#!/bin/sh
# runs the example and compares it with the stored report
cd "$(dirname "$0")/.." || exit 2
( python3 amortize.py 12000 6 --months 12 --summary; python3 amortize.py 12000 6 --months 12 | head -4
) 2>&1 | diff - tests/expected.txt && echo ok
