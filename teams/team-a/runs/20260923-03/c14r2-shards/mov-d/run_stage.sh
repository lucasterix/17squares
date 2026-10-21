#!/bin/zsh
# mov-d: one driver stage.  args: LEVEL SELECTFILE SECS LOG PROCS [DEPTH]
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
DEPTH=${6:-12}
echo "START $1 $2 secs=$3 procs=$5 depth=$DEPTH $(date)" >> $D/stages.log
C14X_JOB_SECONDS=$3 /opt/homebrew/bin/python3 $D/c14x_run.py $1 --fdomain --same-first --select $D/$2 --only 4,136 --procs $5 --depth $DEPTH > $D/$4 2>&1
echo "END $1 $2 rc=$? $(date)" >> $D/stages.log
