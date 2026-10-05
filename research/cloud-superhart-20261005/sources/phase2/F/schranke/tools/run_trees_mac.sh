#!/bin/bash
# Mac-Fassung von run_trees.sh: jeder Treiber in eigener Sitzung (tools/detach.py), damit er das Ende der Shell überlebt.
# usage: tools/run_trees_mac.sh LISTE NSLOTS [Treiber-Optionen]
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh; cd "$S" || exit 1
list=$1; ns=$2; shift 2
mkdir -p slots logs state; echo "$ns" > slots/NSLOTS
while read -r fam rid; do
  [[ -z "$fam" || "$fam" == \#* ]] && continue
  [[ -f STOP_TREES ]] && break
  pid=$(NICE=10 $PY tools/detach.py "logs/treedrv_${fam}_${rid}.out" $PY tools/tree_driver.py "$fam" "$rid" --slots "$ns" "$@")
  echo "$pid $fam $rid" >> pids_trees.txt
  sleep 1
done < "$list"
echo "gestartet: $(wc -l < "$list") Wurzelfälle, NSLOTS=$ns"
