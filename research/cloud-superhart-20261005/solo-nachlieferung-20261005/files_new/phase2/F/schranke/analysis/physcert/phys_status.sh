#!/bin/bash
# Kurzstatus aller physischen Läufe (analysis/phys/logs/r05*.log) auf s17
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/analysis/phys
for f in $(ls -t logs/r05*.log | head -n ${1:-14}); do
  t=$(basename $f .log)
  r=$(grep -E '^RESULT' $f | python3 -c "
import sys,json
s=sys.stdin.read().strip()
if s:
    d=json.loads(s[7:]); print('%-11s M %.5f need %d' % (d['status'], d['M'], d['need']))
" 2>/dev/null)
  if [ -z "$r" ]; then r="läuft: $(grep -E ' it [0-9]+ ' $f | tail -n 1 | sed -E 's/.* it ([0-9]+) .*obj=([0-9.]+).*viol=([0-9]+) t=([0-9.]+).*/it \1 M \2 viol \3 t \4/')"; fi
  echo "$t  $r"
done
