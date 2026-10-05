#!/bin/zsh
# Wartet, bis die letzten Einzel-LPs (cover_driver4) fertig sind, und startet dann die
# Familien-Ströme mit mehr Workern neu (tbnb setzt aus events.jsonl fort).
cd ~/s17/17squares/research/claude-global-20260928/steps/local
NEWNP=${NEWNP:-3}
while pgrep -f cover_driver4.py >/dev/null; do sleep 60; done
echo "$(date) Einzel-LPs fertig, stelle auf NP=$NEWNP pro Strom um"
pkill -f tbnb_mac.sh; sleep 1
pkill -f "tbnb_queue_local.sh"; sleep 1
TP=($(pgrep -f "tbnb.py tbnb_f10_"))
for p in $TP; do pkill -P $p; done       # Worker (multiprocessing spawn) und resource_tracker
kill $TP 2>/dev/null; sleep 5
pkill -f "caffeinate -i ./tbnb_queue_local.sh"
NP=$NEWNP nohup ./tbnb_mac.sh > tbnb_mac.log 2>&1 &
sleep 60
echo "$(date) neu gestartet:"; pgrep -fl "tbnb.py" | grep -v caffeinate
