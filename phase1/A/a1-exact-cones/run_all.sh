#!/bin/bash
# Full reproducible pipeline for A-M1 (a1-exact-cones). Exit code 0 iff every step exits 0.
set -u
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
rc=0
for step in "e1_exact.py" "inventory.py" "cones.py B" "cones_extra.py" "moduli_exact.py" "hessian_distinct.py" \
            "export_rows.py" "make_chart_md.py" "reconcile_full.py" "kappa_float.py B" "fd_check.py" \
            "check_certs.py e1_exact.json certs_B.json cones_extra.json moduli_B.json"; do
  name=$(echo $step | cut -d' ' -f1 | sed 's/.py//')
  $PY $step > run_${name}.log 2>&1; e=$?
  echo "$(date +%H:%M:%S) $step -> exit $e"
  [ $e -ne 0 ] && rc=1
done
$PY make_manifest.py
exit $rc
