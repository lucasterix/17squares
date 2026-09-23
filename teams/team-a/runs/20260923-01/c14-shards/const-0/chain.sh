#!/bin/zsh
# shard const-0 queue runner: chain.sh WAITPID BATCH[:WEIGHTS] ...   (runs batches in order
# after WAITPID exits; each batch file jobs_<B>.json, log run_<B>.log; job limit C14X_JOB_SECONDS)
cd "$(dirname "$0")"
w=$1; shift
while kill -0 $w 2>/dev/null; do sleep 20; done
for spec in "$@"; do
  b=${spec%%:*}; wt=""; [[ $spec == *:* ]] && wt=${spec#*:}
  echo "start $(date)" > run_$b.log
  if [ -n "$wt" ]; then
    C14X_SPLIT_WEIGHTS=$wt /opt/homebrew/bin/python3 c14x_run.py batch "$(cat jobs_$b.json)" >> run_$b.log 2>&1
  else
    /opt/homebrew/bin/python3 c14x_run.py batch "$(cat jobs_$b.json)" >> run_$b.log 2>&1
  fi
  echo "end $(date) rc $?" >> run_$b.log
done
