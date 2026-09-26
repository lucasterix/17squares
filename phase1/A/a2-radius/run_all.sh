#!/bin/bash
# Full reproducible pipeline for A-M2 (a2-radius, chart B'). Exit code 0 iff every step exits 0.
# Producer steps (hessbox, radius_face, bootstrap certificates, genuine configurations), then the independent checker.
set -u
cd "$(dirname "$0")"
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
rc=0
run() {
  name=$1; shift
  nice -n 5 $PY "$@" > run_${name}.log 2>&1; e=$?
  echo "$(date +%H:%M:%S) $name ($*) -> exit $e"
  [ $e -ne 0 ] && rc=1
}
for r in "1 200" "7 1000" "1 125" "1 100" "3 250" "17 1000"; do run hessbox_${r/ /_} hessbox.py $r; done
run radius_face radius_face.py hess_bounds_1_125.json
run boot_fixed_d125 bootstrap.py cert hess_bounds_1_125.json 0 1 1 125
run boot_fixed_d100 bootstrap.py cert hess_bounds_1_100.json 0 1 1 100
run boot_growth_d200 bootstrap.py cert hess_bounds_1_200.json 6741 1000000 1 200
run boot_growth_d7 bootstrap.py cert hess_bounds_7_1000.json 6741 1000000 7 1000
run boot_growth_c4_d100 bootstrap.py certall hess_bounds_1_100.json 337 100000 1 100
run boot_growth_006_d125 bootstrap.py certall hess_bounds_1_125.json 6 1000 1 125
A2_HINFLATE=101/100 run boot_growth_0055_d125_hinf bootstrap.py certall hess_bounds_1_125.json 55 10000 1 125
A2_HINFLATE=101/100 run boot_growth_003_d100_hinf bootstrap.py certall hess_bounds_1_100.json 3 1000 1 100
run hess_signed_1_125 bootstrap2.py hess 1 125
run hess_signed_1_100 bootstrap2.py hess 1 100
run boot2s_growth_c2_d125 bootstrap2.py cert 1 125 6741 1000000 1 125
run boot2s_growth_006_d100 bootstrap2.py cert 1 100 6 1000 1 100
run robust2s_check robust2s_check.py
run genuine_configs genuine_configs.py
run check_a2 check_a2.py
run summary make_summary.py
$PY make_manifest.py
exit $rc
