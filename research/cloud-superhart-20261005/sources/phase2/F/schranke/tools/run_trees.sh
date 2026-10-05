#!/bin/bash
# Baumtreiber für eine Liste von Wurzelfällen starten (F/schranke).  usage: ENVSH=... tools/run_trees.sh LISTE NSLOTS [Treiber-Optionen]
# LISTE: Zeilen "FAM RID".  Alle Treiber laufen gleichzeitig; die Rechenschritte teilen sich NSLOTS Plätze (slots/NSLOTS,
# zur Laufzeit änderbar).  PIDs in pids_trees.txt.  Stopp: Datei STOP_TREES.
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
list=$1; ns=$2; shift 2
mkdir -p slots logs state; echo "$ns" > slots/NSLOTS
while read -r fam rid; do
  [[ -z "$fam" || "$fam" == \#* ]] && continue
  [[ -f STOP_TREES ]] && break
  nohup $PY tools/tree_driver.py "$fam" "$rid" --slots "$ns" "$@" > "logs/treedrv_${fam}_${rid}.out" 2>&1 &
  echo "$! $fam $rid" >> pids_trees.txt
  sleep 1
done < "$list"
echo "gestartet: $(wc -l < "$list") Wurzelfälle, NSLOTS=$ns"
