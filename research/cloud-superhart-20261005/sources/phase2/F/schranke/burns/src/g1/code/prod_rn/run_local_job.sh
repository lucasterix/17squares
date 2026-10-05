#!/bin/zsh
cd ~/s17/17squares/research/claude-global-20260928/steps/local
source .venv/bin/activate
G=/Library/Developer/CommandLineTools/usr/bin/git
export KLEDDAMAG_SRC=~/s17/kleddamag/bounds/4.66001/global_src
export KEEP=keep_orbits_v1.pkl
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
N=$(sysctl -n hw.perflevel0.physicalcpu 2>/dev/null || echo $(( $(sysctl -n hw.ncpu) - 1 )))
echo "Starte mit $N parallelen Mustern"
caffeinate -i python3 -u cover_driver4.py $N 10,8 4 0 > log_local.txt 2>&1
echo "python exit: $?"
$G checkout -b local-results
$G add u*_ucert.json u*_rows.pkl cover4_state_*.json log_local.txt log_cd4_*.txt
$G commit -m "local: f=10,8 certificates"
$G push -u origin local-results
echo "DONE"
