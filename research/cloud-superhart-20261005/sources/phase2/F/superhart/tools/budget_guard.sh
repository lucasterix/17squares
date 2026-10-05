#!/bin/bash
# s17: CPU-Verbrauch seit Boot (user+nice+system aus /proc/stat) alle 5 min protokollieren.  Ab LIMIT_H CPU-h:
# Dateien STOP_QUEUES und STOP_TREES anlegen (Baumtreiber starten keine neuen Schritte) und die in pids_queues.txt
# eingetragenen xargs-PIDs (eigene, explizit) beenden, damit keine neuen Jobs starten; laufende Jobs rechnen zu Ende.  Stopp: Datei STOP_GUARD.
cd /root/schranke || exit 1
LIMIT_H=${LIMIT_H:-255}
while true; do
  read -r _ u n s _ < /proc/stat
  h=$(awk -v u=$u -v n=$n -v s=$s 'BEGIN{printf "%.2f", (u+n+s)/100/3600}')
  echo "$(date '+%H:%M:%S') cpu_h=$h limit=$LIMIT_H" >> logs/budget_guard.log
  if awk -v h=$h -v l=$LIMIT_H 'BEGIN{exit !(h>=l)}'; then
    touch STOP_QUEUES STOP_TREES
    for p in $(cat pids_queues.txt 2>/dev/null); do kill "$p" 2>/dev/null && echo "$(date '+%H:%M:%S') xargs $p beendet" >> logs/budget_guard.log; done
    break
  fi
  [[ -f STOP_GUARD ]] && break
  sleep 300
done
