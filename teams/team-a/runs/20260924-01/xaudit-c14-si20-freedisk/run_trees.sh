#!/bin/sh
# usage (from xaudit-c14-si20-freedisk): sh run_trees.sh r2/certs_0 r3/certs_0
# every python run is limited to 1150 s by perl alarm; progress is checkpointed per job, reruns resume.
P=../c14-si20-freedisk/run
for f in "$@"; do
  out=out/t_$(echo $f | tr '/' '_').jsonl
  n=0
  while [ $n -lt 60 ]; do
    perl -e 'alarm shift; exec @ARGV' 1150 /opt/homebrew/bin/python3 xa_verify.py trees $out $P/$f.jsonl.gz >> out/run_trees.log 2>&1 && break
    n=$((n+1))
  done
  echo "done $f after $n restarts" >> out/run_trees.log
done
