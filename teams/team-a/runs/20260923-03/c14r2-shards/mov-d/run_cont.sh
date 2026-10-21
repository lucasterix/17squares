#!/bin/zsh
# mov-d (run-04): stage t3 = checkpointed decoupled mtriples (c14x_cont.py) on the 5 residual
# si-4 multisets chh, hhe, bhh, ahh, hhh (sel_t3.json), 2 procs, 1200 s slices, depth 12 per slice.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
echo "START cont mtriples sel_t3.json slice=1200 procs=2 depth=12 symm $(date)" >> $D/stages.log
/opt/homebrew/bin/python3 $D/c14x_cont.py run mtriples sel_t3.json --procs 2 --slice 1200 --depth 12 --symm >> $D/run_t3.log 2>&1
echo "END cont sel_t3.json rc=$? $(date)" >> $D/stages.log
