#!/bin/sh
# si20-closure-audit replay (from the worktree root or anywhere): about 1 minute on one CPU.
# Never run with python -O (assertion-based checkers).
set -e
D="$(cd "$(dirname "$0")" && pwd)"
P=/opt/homebrew/bin/python3
cd "$D"
$P -B sa_struct.py          | tee out/sa_struct.log
$P -B sa_s2.py              | tee out/sa_s2.log
$P -B sa_union.py           | tee out/sa_union.log
$P -B sa_closure.py         | tee out/sa_closure.log
$P -B sa_symm.py            | tee out/sa_symm.log
$P -B sa_controls.py        | tee out/sa_controls.log
# information only (runs a sha256-pinned scratchpad COPY of the inherited kernel; not evidence):
$P -B sa_kernel_rows_xcheck.py | tee out/sa_kernel_rows_xcheck.log
echo "SA RUN_ALL PASS"
