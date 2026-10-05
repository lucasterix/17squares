#!/bin/bash
# Baumtreiber mit neuem Code neu starten (F/schranke).  usage: ENVSH=... tools/restart_trees.sh LISTE NSLOTS [Treiber-Optionen]
# 1. alte Treiber beenden (nur eigene PIDs aus pids_trees.txt); ihre laufenden Schritte rechnen weiter, die neuen Treiber
#    warten auf sie (tree_driver.inflight) und rechnen nichts doppelt;
# 2. Plätze rampen (tools/slot_ramp.py): NSLOTS = Ziel - verwaiste Schritte, damit nichts überbucht wird;
# 3. neue Treiber für dieselbe Liste (setzen bei den Zwischenständen fort);
# 4. auto_cert2 neu (eigene PID), damit neue Zustandsarten (N0) geprüft werden.
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
list=$1; ns=$2; shift 2
if [[ -f pids_trees.txt ]]; then
  while read -r pid fam rid; do kill "$pid" 2>/dev/null; done < pids_trees.txt
  mv pids_trees.txt "pids_trees_$(date +%H%M%S).txt"
fi
sleep 3
echo 1 > slots/NSLOTS
nohup $PY tools/slot_ramp.py "$ns" > logs/slot_ramp.log 2>&1 &
while read -r fam rid; do
  [[ -z "$fam" || "$fam" == \#* ]] && continue
  nohup $PY tools/tree_driver.py "$fam" "$rid" --slots 1 "$@" > "logs/treedrv_${fam}_${rid}.out" 2>&1 &
  echo "$! $fam $rid" >> pids_trees.txt
  sleep 0.5
done < "$list"
A=$(ps -eo pid,args | grep "bash tools/auto_cert2.sh" | grep -v grep | awk '{print $1}')
for p in $A; do kill "$p"; done
( NPAR=${NPAR:-3} nohup tools/auto_cert2.sh > /dev/null 2>&1 & )
echo "neu gestartet: $(wc -l < pids_trees.txt) Treiber, Ziel NSLOTS=$ns, auto_cert2 alt: $A"
