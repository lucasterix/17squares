#!/bin/zsh
# mov-d (run-04 resume): stage t2 = decoupled mtriples on the 6 residual si-4 multisets,
# one select file per multiset, cheapest expected first; 2 procs, 1800 s/job, depth 12.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
for k in 1 2 3 4 5 6; do
  $D/run_stage.sh mtriples sel_t2_$k.json 1800 run_t2_$k.log 2 12
done
echo "CHAIN t2 DONE $(date)" >> $D/stages.log
