#!/bin/sh
# Full own cover, resumable, chunks of 500 rows per python invocation.
# usage: run_full.sh START END PART   (writes $RUN/full_$PART.jsonl)
D=$(cd "$(dirname "$0")" && pwd)
RUN=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/xaudit-ext461-indep
EXT=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo
s=$1
while [ $s -lt $2 ]; do
  e=$((s+500)); [ $e -gt $2 ] && e=$2
  /opt/homebrew/bin/python3 $RUN/xsweep.py $EXT/global-certificate.json $RUN/full_$3.jsonl $s:$e --spots 2 >> $RUN/full_$3.log 2>&1 || { echo FAIL chunk $s >> $RUN/full_$3.log; exit 1; }
  s=$e
done
echo DONE >> $RUN/full_$3.log
