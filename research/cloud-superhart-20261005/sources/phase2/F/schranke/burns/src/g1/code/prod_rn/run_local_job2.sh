#!/bin/zsh
# Lauf nach CLOUD_DECISION.md: c>=1 für f=10,8 + ein 0334-Nachlauf, danach commit/push
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
source .venv/bin/activate
G=/Library/Developer/CommandLineTools/usr/bin/git
export KLEDDAMAG_SRC=~/s17/kleddamag/bounds/4.66001/global_src
export KEEP=keep_orbits_v1.pkl CHECK_SAFETY=1e-4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
NPAR=${NPAR:-5}
( ROWLIB=u10_none_0334_rows.pkl ROWACTIVE=0 ROWD4=0 caffeinate -i python3 -u run_untied_cert6.py 10 - 0,3,3,4 > log_cd4_u10_none_0334_rerun.txt 2>&1 ) &
caffeinate -i python3 -u cover_driver4.py $NPAR 10,8 4 1 > log_cover_local_c1.txt 2>&1
echo "driver exit: $?"
wait
$G add -- u*_ucert.json u*_ucert_pool.json u*_rows.pkl cover4_state_*.json log_cover_local_c1.txt log_cd4_*.txt auto_prune.log
$G commit -m "local: f=10,8 c>=1 run finished"
$G push origin local-results
echo "DONE"
