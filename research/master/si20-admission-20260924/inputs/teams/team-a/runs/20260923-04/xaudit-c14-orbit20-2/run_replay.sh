#!/bin/sh
# Full replay of every certificate of c14-orbit20-2 with the auditor's own kernel (xk_verify.py), two processes.
# Run from this directory:  sh run_replay.sh   (about 20-40 min wall on a loaded machine)
P=../c14-orbit20-2
T=$P/certs_tile
R=$P/certs_derived
/opt/homebrew/bin/python3 xk_verify.py out/xk_replay_A.json \
  $T/S_0102_p $T/S_010B_p $T/S_010B_m $T/S_0B0B_p \
  $R/S_0102_p__D $R/S_0102_p__H $R/S_0102_p__DH $R/S_010B_p__D $R/S_010B_p__H $R/S_010B_p__DH \
  $R/S_010B_m__D $R/S_010B_m__H $R/S_010B_m__DH $R/S_0B0B_p__D \
  $T/H1H1_pm $T/H1H1_pp $T/H1H1_pm_tb $T/H1H1_pm_ta $T/H1H1_pp_ta \
  $R/H1H1_pp__D $R/H1H1_pm__DS $R/H1H1_pm_tb__DS $R/H1H1_pm_ta__DS $R/H1H1_pp_ta__D > out/xk_replay_A.log 2>&1 &
/opt/homebrew/bin/python3 xk_verify.py out/xk_replay_B.json \
  $R/H1H1_pp__H $R/H1H1_pp__DH $R/H1H1_pm__H $R/H1H1_pm__HDS \
  $R/H1H1_pm_tb__H $R/H1H1_pm_tb__HDS $R/H1H1_pm_ta__H $R/H1H1_pm_ta__HDS \
  $R/H1H1_pp_ta__H $R/H1H1_pp_ta__DH > out/xk_replay_B.log 2>&1 &
wait
tail -1 out/xk_replay_A.log out/xk_replay_B.log
