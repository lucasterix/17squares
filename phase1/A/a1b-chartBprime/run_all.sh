#!/bin/bash
# Full reproducible pipeline for A-M1' (a1b-chartBprime, corrected chart B'). Exit code 0 iff every step exits 0.
# e1_exact.json and inventory.json are verbatim copies of A1's certified files (sha256 in MANIFEST.json);
# e1_exact.py/inventory.py are NOT re-run here (e1_exact.py writes to phase1/shared, which is read-only for this agent);
# the independent checker re-derives E1 and the full inventory from the tex formulas.
set -u
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
rc=0
for step in "cones.py Bp" "cones_extra.py" "moduli_exact.py" "hessian_distinct.py" "export_rows.py" \
            "kappa_float.py Bp" "fd_check.py" "relaxation_control.py" "reconcile_a4.py" "make_checker.py" \
            "check_certs_Bprime.py e1_exact.json certs_Bprime.json cones_extra_Bprime.json moduli_Bprime.json rows_exact_Bprime.json a1_orig/certs_B.json" \
            "make_chart_md.py"; do
  name=$(echo $step | cut -d' ' -f1 | sed 's/.py//')
  nice -n 5 $PY $step > run_${name}.log 2>&1; e=$?
  echo "$(date +%H:%M:%S) $step -> exit $e"
  [ $e -ne 0 ] && rc=1
done
$PY make_manifest.py
exit $rc
