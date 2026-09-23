#!/bin/zsh
# mov-d: wait until the two running A-D jobs of stage c1 are recorded, then stop c1 and start c2
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
until grep -q 'mpairs_136_1e110e11-1e220e01_mp ' run_c1.log && grep -q 'mpairs_136_1e110e11-1e220e01_mm ' run_c1.log; do sleep 5; done
sleep 2
pkill -f "$D/run_stage.sh"; pkill -f "$D/c14x_run.py"
sleep 2
echo "SWITCH c1 -> c2 (exact min cover, heavy hole weight 2) $(date)" >> $D/stages.log
$D/run_stage.sh mpairs sel_c2.json 1800 run_c2.log 2
