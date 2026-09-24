#!/bin/zsh
# mov-d (run-04): at the next t4 slice record, stop t4 and run t5 = hhh, ahh, chh (hhh is cheaper).
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
n0=-1
until [ $(grep -c "slices" run_t4.log) -gt $n0 ] || grep -q "END t4" stages.log; do sleep 3; done
sleep 1
pkill -f switch_t4.sh; pkill -f "c14x_cont.py"; sleep 2
rm -f certs/*.jsonl.gz.tmp(N) certs/*.cont.json(N)
echo "STOPPED t4 $(date) (reorder: hhh before ahh)" >> stages.log
echo "START cont mtriples sel_t5.json slice=1200 procs=2 depth=12 symm $(date)" >> stages.log
/opt/homebrew/bin/python3 $D/c14x_cont.py run mtriples sel_t5.json --procs 2 --slice 1200 --depth 12 --symm >> $D/run_t5.log 2>&1
echo "END t5 rc=$? $(date)" >> stages.log
