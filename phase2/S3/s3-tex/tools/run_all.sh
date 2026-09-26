#!/bin/bash
# Rebuild local_e1_v2.tex/.pdf and all checks. Exit codes are appended to logs/exit_codes.txt.
set -u
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd "$D"; mkdir -p logs build
: > logs/exit_codes.txt
step() { name=$1; shift; "$@" > "logs/$name.log" 2>&1; ec=$?; echo "$name $ec" >> logs/exit_codes.txt; }
step gen_tables      $PY tools/gen_tables.py
step check_formulas  $PY tools/check_formulas.py
step hashcheck       $PY tools/hashcheck.py
step build           $PY tools/build.py
step tectonic        /opt/homebrew/bin/tectonic --keep-logs --outdir build local_e1_v2.tex
step constants_check $PY tools/constants_check.py
step constants_report $PY tools/constants_report.py
echo "done $(date)" >> logs/exit_codes.txt
cat logs/exit_codes.txt
