#!/bin/bash
# Exakte Prüfung der Blätter eines Teilungsbaums in einem Baumverzeichnis (F/schranke, 04.10.2026).
# Alle 2 min: ausgeschlossene Blätter aus FTDIR/state/tree_<FAM>_<RID>.json ohne Prüfergebnis -> tools/cert_root.sh
# (Verdichtung + unveränderter Prüfweg; ENVSH = FTDIR/env.sh, Zertifikate in FTDIR/certs), höchstens PAR gleichzeitig;
# danach tools/tree_certify.py mit S = FTDIR.  Endet, wenn der Baum PASS meldet oder die Datei STOP_CERT existiert.
# usage: tools/ft_certloop.sh FTDIR FAM RID [PAR]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$M/$1; FAM=$2; RID=$3; PAR=${4:-1}
cd $M
LOG=$FT/logs/certloop_${FAM}_${RID}.log
while true; do
  [ -f $FT/STOP_CERT ] && break
  source $M/env.sh
  for nid_tag in $($PY -c "
import json
t = json.load(open('$FT/state/tree_${FAM}_${RID}.json'))
for nid, nd in t['nodes'].items():
    if nd['status'] == 'excluded' and nd.get('final_tag'):
        print('%s:%s' % (nid, nd['final_tag']))
" 2>/dev/null); do
    nid=${nid_tag%%:*}; tag=${nid_tag##*:}; b=${FAM}_${nid}_${tag}
    [ -f $FT/certs/${b}_js_out.json ] && continue
    [ -f $FT/tmp/certstart_${b} ] && continue
    n=$(ps -Ao args | grep "tools/cert_root.sh" | grep -v grep | wc -l | tr -d ' ')
    [ $n -ge $((PAR + 1)) ] && break
    touch $FT/tmp/certstart_${b}
    echo "$(date +%H:%M) Prüfung startet $b" >> $LOG
    ( nice -n 5 $M/tools/cert_root.sh $FT/state/${b}.pkl $FT/env.sh >> $LOG 2>&1
      echo "$(date +%H:%M) Prüfung fertig $b" >> $LOG ) &
    sleep 5
  done
  r=$(S=$FT $PY $M/tools/tree_certify.py $FAM $RID 2>&1 | tail -1)
  echo "$(date +%H:%M) $r" >> $LOG
  case "$r" in *" PASS "*) break;; esac
  sleep 120
done
