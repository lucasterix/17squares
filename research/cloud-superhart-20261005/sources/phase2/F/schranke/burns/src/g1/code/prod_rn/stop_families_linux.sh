#!/bin/bash
# Sicherer Stopp der tbnb-Läufe (Linux: Server / Workstation-WSL): erst Wrapper und Queues, dann die
# Steuerprozesse hart (sonst schreiben sie beim Tod der Worker 'error'-Ergebnisse), zuletzt die Worker.
# Danach werden eventuelle 'error'-Ergebnisse aus events.jsonl entfernt (diese Knoten werden neu gerechnet).
cd "$(dirname "$0")"
pkill -f "[s]erver_run.sh"; pkill -f "[w]s_run.sh"; pkill -f "[t]bnb_queue_local.sh"; sleep 1
for pid in $(pgrep -f "python3 -u [t]bnb"); do
  pp=$(ps -o ppid= -p $pid | tr -d ' '); case "$(ps -o command= -p $pp)" in *tbnb*) ;; *) kill -9 $pid;; esac
done
sleep 2; pkill -f "python3 -u [t]bnb"; sleep 3; pkill -9 -f "python3 -u [t]bnb"; sleep 1
echo "verbleibende tbnb-Prozesse: $(ps -eo command | grep -c '^python3 -u [t]bnb')"
for d in tbnb_f*_c*; do
  [ -f $d/events.jsonl ] || continue
  n=$(grep -c '"status": "error"' $d/events.jsonl)
  if [ "$n" -gt 0 ]; then cp $d/events.jsonl $d/events.jsonl.bak_$(date +%H%M); grep -v '"status": "error"' $d/events.jsonl > $d/events.tmp && mv $d/events.tmp $d/events.jsonl; echo "$d: $n error-Ergebnis(se) entfernt"; fi
  python3 -c "import json,sys;[json.loads(l) for l in open('$d/events.jsonl')]" && echo "$d: events.jsonl ok"
done
sync
