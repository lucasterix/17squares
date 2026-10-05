#!/bin/bash
# Frische Blattprüfungen für einen Teilbaum (Cloud-Lauf 05.10.2026): alle 60 s ausgeschlossene Blätter unter PREFIX ohne frische
# Quittung (work/fresh/<TREE>/<b>_fresh.json) an fresh_cert.sh geben, höchstens MAXPAR gleichzeitig (Zahl in work/fresh/CERTPAR
# zur Laufzeit änderbar).  Ende mit der Datei work/fresh/STOP_CERTLOOP.  Liest keine historischen Quittungen.
# usage: fresh_certloop.sh TREE FAM RID PREFIX MAXPAR
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; FAM=$2; RID=$3; PREFIX=$4; echo "${5:-1}" > $W/fresh/CERTPAR
source $W/env.sh
cloud_use_tree $TREE
LOG=$W/fresh/logs/certloop_${TREE}_${PREFIX}.log
while [ ! -f $W/fresh/STOP_CERTLOOP ]; do
  MAXPAR=$(cat $W/fresh/CERTPAR 2>/dev/null || echo 1)
  for b in $($PY -c "
import json,sys
t=json.load(open('$S/state/tree_${FAM}_${RID}.json'))
for nid,nd in t['nodes'].items():
    if nd['status']=='excluded' and nd.get('final_tag') and (nid=='$PREFIX' or nid.startswith('$PREFIX.')):
        print('%s:%s' % (nid, nd['final_tag']))
" 2>/dev/null); do
    nid=${b%%:*}; tag=${b##*:}; base=${FAM}_${nid}_${tag}
    [ -f $W/fresh/$TREE/${base}_fresh.json ] && continue
    [ -f $W/fresh/$TREE/${base}.started ] && continue
    n=$(ps -eo args | grep "fresh_cert.sh" | grep -v grep | wc -l)
    [ $n -ge $MAXPAR ] && break
    mkdir -p $W/fresh/$TREE; touch $W/fresh/$TREE/${base}.started
    echo "$(date -u +%H:%M:%S) start $base" >> $LOG
    ( nice -n 5 $W/fresh/tools/fresh_cert.sh $TREE $FAM $nid $tag >> $LOG 2>&1; echo "$(date -u +%H:%M:%S) fertig $base" >> $LOG ) &
    sleep 2
  done
  sleep 60
done
echo "$(date -u +%H:%M:%S) Ende (STOP_CERTLOOP)" >> $LOG
