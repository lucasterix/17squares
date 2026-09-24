#!/bin/sh
# independent re-derivation of every row of the centre-box record, in job ranges (each run <= 1150 s)
for r in "$@"; do
  perl -e 'alarm shift; exec @ARGV' 1150 /opt/homebrew/bin/python3 cert/fd_indep.py --jobs=$r out/tip_record.jsonl > out/indep_tip/jobs_$(echo $r | tr ':' '_').log 2>&1
done
