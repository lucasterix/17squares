#!/bin/zsh
# mov-d (run-04): probe pass = one 300 s slice per canonical job (order hhe, bhh, ahh, hhh, chh),
# then the main pass on sel_t3.json with 1200 s slices; both with --symm.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
echo "START probe mtriples sel_t3p.json slice=300 rounds=1 symm $(date)" >> $D/stages.log
/opt/homebrew/bin/python3 $D/c14x_cont.py run mtriples sel_t3p.json --procs 2 --slice 300 --depth 12 --rounds 1 --symm >> $D/run_t3.log 2>&1
echo "END probe rc=$? $(date)" >> $D/stages.log
