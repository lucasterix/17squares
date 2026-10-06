#!/bin/bash
# Alle Wandfälle eines Hug-Knotens: LP (physical_hug_lp.py) -> case_cert.sh, höchstens PAR gleichzeitig (Zahl in hug/PAR änderbar).
# Ende mit hug/STOP.  usage: node_all.sh TREE TREEJSON NODE SRCSTATE TAGPREFIX OUTDIR
W=/home/user/17squares/research/cloud-superhart-20261005/work; H=$W/hug
TREE=$1; TJ=$2; NODE=$3; SRC=$4; PRE=$5; OUT=$6
source $W/env.sh; cloud_use_tree $TREE; export TB_WIDTHS=1/1500 THM_LIBS=0; mkdir -p $OUT
python3 $H/tools/hug_cases.py $S/state/$TJ $NODE $PRE > $OUT/cases.jsonl
while read -r line; do
  [ -f $H/STOP ] && break
  tag=$(echo "$line" | python3 -c "import json,sys;print(json.load(sys.stdin)['tag'])"); cnt=$(echo "$line" | python3 -c "import json,sys;print(json.dumps(json.load(sys.stdin)['counts']))")
  [ -f $OUT/${tag}_py.json ] && [ -f $OUT/${tag}_js.json ] && continue
  while [ $(pgrep -c -P $$) -ge $(cat $H/PAR 2>/dev/null || echo 2) ]; do sleep 20; done
  ( cd $S; if ! grep -q RESULT $H/logs/$tag.log 2>/dev/null; then nice -n 5 $PY $H/tools/physical_hug_lp.py $SRC --counts "$cnt" --tag $tag --maxit 60 --budget 14400 < /dev/null > $H/logs/$tag.log 2>&1; fi
    st=$(grep RESULT $H/logs/$tag.log | python3 -c "import json,sys;r=json.loads(sys.stdin.read()[7:]);print('ok' if r['M']<r['need'] else 'offen')" 2>/dev/null)
    if [ "$st" = ok ]; then $H/case_cert.sh $TREE $tag $OUT >> $OUT/cert.log 2>&1; else echo "$tag LP nicht ausgeschlossen" >> $OUT/cert.log; fi ) &
  sleep 2
done < $OUT/cases.jsonl
wait; echo FERTIG >> $OUT/cert.log
