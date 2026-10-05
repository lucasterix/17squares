#!/bin/bash
# Mac: alle 30 min Kettenbeobachter (tools/chain_watch.py) über alle Bäume; Stopp: Datei STOP_WATCH.
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh; cd "$S" || exit 1
while true; do
  $PY tools/chain_watch.py --max 40 --budget 25 --par 2 >> logs/chain_watch.log 2>&1
  ls burns/ALARM_*.json > /dev/null 2>&1 && echo "$(date '+%H:%M:%S') ALARM-Dateien vorhanden" >> logs/chain_watch.log
  [[ -f STOP_WATCH ]] && break
  sleep 1800
done
