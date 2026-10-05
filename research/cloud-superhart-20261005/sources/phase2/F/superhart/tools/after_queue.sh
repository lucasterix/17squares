#!/bin/bash
# s17: Baumtreiber für Wurzeln starten, sobald ihr alter Warteschlangen-Job (triage_b/rounds_b/children_b) beendet ist.
# usage: ENVSH=... tools/after_queue.sh LISTE NSLOTS [Treiber-Optionen]      (LISTE: Zeilen "FAM RID")
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
list=$1; ns=$2; shift 2
declare -A started
while true; do
  left=0
  while read -r fam rid; do
    [[ -z "$fam" || -n "${started[$fam:$rid]}" ]] && continue
    busy=$(ps -eo args | grep -E "triage_b.sh|rounds_b.sh|children_b.sh" | grep -v grep | grep -E "$fam:$rid( |$)|$fam ${rid//./\\.} " | wc -l)
    if [[ "$busy" == 0 && ! -f STOP_TREES ]]; then
      nohup $PY tools/tree_driver.py "$fam" "$rid" --slots "$ns" "$@" > "logs/treedrv_${fam}_${rid}.out" 2>&1 &
      echo "$! $fam $rid" >> pids_trees.txt
      echo "$(date '+%H:%M:%S') Baum gestartet: $fam $rid" >> logs/after_queue.log
      started[$fam:$rid]=1
    else
      left=$((left + 1))
    fi
  done < "$list"
  [[ $left == 0 ]] && break
  sleep 300
done
echo "$(date '+%H:%M:%S') alle gestartet" >> logs/after_queue.log
