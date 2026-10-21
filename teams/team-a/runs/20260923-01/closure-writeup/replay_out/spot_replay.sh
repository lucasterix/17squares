#!/bin/sh
# Spot replay (information only) with COPIES of the adversaries' verifiers; see REPORT.md.
R=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01
C=$R/closure-writeup
PY="/opt/homebrew/bin/python3 -B"
cd $C/replay_out
perl -e 'alarm shift; exec @ARGV' 1100 $PY $C/replay_copies/ax_verify_copy.py $R/joint-x-decide/certs --mode X --classes C1f:0,C1i:1,SW:0,C0:3,C2f:2 --procs 2 --out $C/replay_out/ax_X_spot.json > ax_X_spot.log 2>&1
perl -e 'alarm shift; exec @ARGV' 1100 $PY $C/replay_copies/ax_verify_copy.py $R/joint-x-decide/certs_R --mode R --sc1 --classes C1f:2,C2i:0,SW:1 --procs 2 --out $C/replay_out/ax_R_spot.json > ax_R_spot.log 2>&1
perl -e 'alarm shift; exec @ARGV' 1100 $PY $C/replay_copies/xv_verify_copy.py certs switch0 2 > xv_certs_switch0.log 2>&1
perl -e 'alarm shift; exec @ARGV' 1100 $PY $C/replay_copies/xv_verify_copy.py certs_full switch1 2 > xv_certsfull_switch1.log 2>&1
perl -e 'alarm shift; exec @ARGV' 1100 $PY $C/replay_copies/ax_verify_copy.py $R/joint-x-decide/certs_R --mode R --sc1 --classes C1c:1 --procs 2 --out $C/replay_out/ax_R_C1c1.json > ax_R_C1c1.log 2>&1
echo SPOT-DONE > spot_done.flag
