#!/bin/bash
# Reproducibility re-run (subset) in a separate directory; compares sha256 with repro/hashes_run1.txt.
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
for r in "1 200" "7 1000" "1 125" "1 100" "17 1000" "3 250"; do nice -n 5 $PY hessbox.py $r > /dev/null 2>&1 || echo "hessbox $r FAILED"; done
nice -n 5 $PY radius_face.py hess_bounds_1_125.json > radius_face.log 2>&1 || echo "radius_face FAILED"
nice -n 5 $PY bootstrap.py cert hess_bounds_1_125.json 0 1 1 125 > boot_fixed_d125.log 2>&1 || echo "boot fixed FAILED"
nice -n 5 $PY bootstrap.py cert hess_bounds_1_200.json 6741 1000000 1 200 > boot_growth_d200.log 2>&1 || echo "boot growth FAILED"
nice -n 5 $PY genuine_configs.py > genuine.log 2>&1 || echo "genuine FAILED"
shasum -a 256 bootstrap_*.json radius_face_1_125.json hess_bounds_*.json genuine_configs.json > hashes_run2.txt
echo "== comparison with run 1 =="
while read h f; do
  h1=$(grep " $f\$" ../hashes_run1.txt | cut -d' ' -f1)
  if [ "$h" == "$h1" ]; then echo "IDENTICAL $f"; else echo "DIFFERENT $f"; fi
done < hashes_run2.txt
