#!/bin/zsh
# mov-d (run-04): after the 4 hhh probe slices are recorded, stop the probe (before the chh
# probe slices) and start the main pass t4 on sel_t4.json = ahh, hhh, chh (1200 s slices, --symm).
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
until [ $(grep -c '^mtriples_04_0e111e22-0e111e22-0e111e22_' run_t3.log) -ge 4 ] || grep -q "END probe" stages.log; do sleep 3; done
pkill -f run_probe.sh; pkill -f "c14x_cont.py"; sleep 2
rm -f certs/*.jsonl.gz.tmp(N) certs/*.cont.json(N)
echo "STOPPED probe after the hhh slices $(date) (chh probe slices skipped)" >> stages.log
echo "START cont mtriples sel_t4.json slice=1200 procs=2 depth=12 symm $(date)" >> stages.log
/opt/homebrew/bin/python3 $D/c14x_cont.py run mtriples sel_t4.json --procs 2 --slice 1200 --depth 12 --symm >> $D/run_t4.log 2>&1
echo "END t4 rc=$? $(date)" >> stages.log
