#!/bin/bash
# Einzelne Baumtreiber mit neuen Optionen neu starten (F/schranke).  usage: ENVSH=... tools/restart_some.sh LISTE [Treiber-Optionen]
# LISTE: Zeilen "FAM RID".  Nur eigene PIDs aus pids_trees.txt; laufende Schritte rechnen weiter, der neue Treiber wartet
# auf sie (inflight) und setzt bei den Zwischenständen fort.
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
list=$1; shift
while read -r fam rid; do
  [[ -z "$fam" || "$fam" == \#* ]] && continue
  pid=$(grep " $fam $rid\$" pids_trees.txt | awk '{print $1}' | tail -1)
  [[ -n "$pid" ]] && kill "$pid" 2>/dev/null
  grep -v " $fam $rid\$" pids_trees.txt > pids_tmp; mv pids_tmp pids_trees.txt
  nohup $PY tools/tree_driver.py "$fam" "$rid" "$@" > "logs/treedrv_${fam}_${rid:0:40}.out" 2>&1 &
  echo "$! $fam $rid" >> pids_trees.txt
  echo "neu: $fam $rid (alt $pid)"
  sleep 0.5
done < "$list"
# Hinweis (02.10. 10:40): nach dem Neustart vieler Treiber zusätzlich tools/slot_ramp.py ZIEL starten, sonst überbuchen
# die verwaisten Schritte den Rechner.
