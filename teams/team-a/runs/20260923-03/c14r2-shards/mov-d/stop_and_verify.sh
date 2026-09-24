#!/bin/zsh
# mov-d (run-04): at the planned stop time, end t5 and run the final verification (2 procs)
# with the byte-identical producer verifier copy c14x_verify.py.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
until [ $(date +%H%M) -ge 0350 ] && [ $(date +%H) -lt 12 ]; do sleep 10; done
pkill -f switch_t5.sh; pkill -f "c14x_cont.py"; sleep 3
rm -f certs/*.jsonl.gz.tmp(N) certs/*.cont.json(N)
echo "STOPPED t5 at the planned stop $(date)" >> stages.log
echo "START verify_v2 (C14X_VERIFY_PROCS=2) $(date)" >> stages.log
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 $D/c14x_verify.py $D/certs > $D/verify_v2.log 2>&1
rc=$?
cp certs/verify.json verify_v2.json
echo "END verify_v2 rc=$rc $(date)" >> stages.log
echo VDONE >> verify_v2.log
