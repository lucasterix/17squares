#!/bin/bash
# quick status summary of all running work
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
echo "== jobs"; ps -eo etime,args | grep -E "python3 -u|node verify" | grep -v grep | grep -v timeout | cut -c1-90
for s in cover_state_12_13_14_15_16.json cover_state_11.json; do
  [ -f $s ] && python3 -c "
import json; d=json.load(open('$s')); print('$s', 'covered', len(d['covered']), 'failed', len(d['failed']), 'running', list(d['running'].values()))"
done
echo "== recent results"; for f in $(ls -t log_*.txt | head -40); do grep -H -E "^RESULT|^EXACT" $f 2>/dev/null | tail -1; done | cut -c1-150 | head -20
