#!/bin/bash
# "Bänder zuerst" (F/schranke, 02.10.2026): Bäume in S/bf (eigener Zustand, Logs, Zertifikate; code/data/tools/slots verlinkt)
# mit --grid an der Wurzel starten.  Wurzelzustände (s0, PRk) werden aus S/state kopiert (die Wurzel-LP-Runden entfallen).
# usage: [BFDIR=bf2] tools/bf_launch.sh HOST PAR GRID   (Bäume dieses Rechners aus data/root_trees.json, offen = Baum nicht geschlossen)
source /root/schranke/env.sh; M=$S; B=$M/${BFDIR:-bf}
HOST=$1; PAR=${2:-8}; GRID=${3:-20}
mkdir -p $B/state $B/logs $B/certs $B/tmp
cd $B && for d in code data tools kleddamag burns slots; do [ -e $d ] || ln -s ../$d $d; done
[ -f $B/env.sh ] || sed "s#^export S=/root/schranke\$#export S=$B#; s#PYTHONPYCACHEPREFIX=\$S/pycache NUMBA_CACHE_DIR=\$S/numba_cache#PYTHONPYCACHEPREFIX=/root/schranke/pycache NUMBA_CACHE_DIR=/root/schranke/numba_cache#" $M/env.sh > $B/env.sh
grep -q EARLY_OPEN $B/env.sh || echo "export EARLY_OPEN=0.02 EARLY_OPEN_IT=10 BF_MINGAP=0.012" >> $B/env.sh
source $B/env.sh
SLOTS=$(cat $M/slots/GOV_CAP 2>/dev/null || echo 16)
for key in $($PY -c "
import json,os
c=json.load(open('$M/data/root_trees.json'))
for k,v in sorted(c.items()):
    if v['host']!='$HOST': continue
    if '${ONLY:-}' and k not in '${ONLY:-}'.split(';'): continue
    fam,rid=k.split()
    t=json.load(open('$M/state/tree_%s_%s.json'%(fam,rid)))
    st=[n['status'] for n in t['nodes'].values()]
    if any(s in ('pending','running','error','open_budget','residual') for s in st): print(k.replace(' ','|'))
"); do
  fam=${key%|*}; rid=${key#*|}
  if ps -eo args | grep -F "$B/tools/tree_driver.py $fam $rid " | grep -vq "grep"; then echo "läuft schon: $fam $rid"; continue; fi
  for f in $M/state/${fam}_${rid}_s0.pkl $M/state/${fam}_${rid}_PR*.pkl; do [ -f "$f" ] && [ ! -f $B/state/$(basename $f) ] && cp -p "$f" $B/state/; done
  nohup $PY $B/tools/tree_driver.py $fam $rid --slots 32 --par $PAR --rss_gb 8 --max_nodes 5000 --prio 30 --root_rounds 9 --node_rounds 20 \
      --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support --tilt_first --band_fast --sib_warm --grid "$GRID" \
      < /dev/null > $B/logs/treedrv_${fam}_${rid}.out 2>&1 &
  echo "$! $fam $rid" >> $B/pids.txt; echo "gestartet $fam $rid (PID $!)"
  sleep 1
done
