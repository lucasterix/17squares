#!/bin/zsh
# spot check runner: kernel A then kernel B on spot/view (2 processes at most)
PY=/opt/homebrew/bin/python3
cd "$(dirname "$0")"
for lv in singles msingles pairs mpairs; do $PY kA_run.py $lv 2 spot/view spot/kA_out >> logs/spot_kA.log 2>&1; done
C14X_VERIFY_PROCS=2 $PY kernelB/c14x_verify.py spot/view > logs/spot_kB.log 2>&1
$PY spot_check.py compare > logs/spot_compare.log 2>&1
echo SPOT DONE >> logs/spot_compare.log
