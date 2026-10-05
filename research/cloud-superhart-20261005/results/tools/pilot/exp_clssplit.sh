#!/bin/bash
# Experiment (NUMERISCH): wie exp_midsplit.sh, aber Klassen aus Datei. usage: exp_clssplit.sh TREE FAM CLS SRCPKL TAG CLASSIDX K PAR
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; FAM=$2; CLS=$3; SRC=$4; TAG=$5; CI=$6; K=$7; PAR=$8
SP=/tmp/claude-0/-home-user-17squares/5fe75839-5d11-5d65-8612-2c55919a4dc0/scratchpad/ms
source $W/prod/prod_env.sh $TREE || exit 2
cd $S
$PY tools/node_ops.py children_split --fam $FAM --id x.$TAG.c$CI.$K --classes $CLS --split "[$CI,\"t\",$K]" > $SP/$TAG.c$CI.$K.split.json
n=$($PY -c "import json;print(len(json.load(open('$SP/$TAG.c$CI.$K.split.json'))['children']))")
for ((j=0;j<n;j++)); do
  $PY -c "import json;d=json.load(open('$SP/$TAG.c$CI.$K.split.json'));json.dump(d['children'][$j]['classes'],open('$SP/$TAG.c$CI.$K.$j.cls.json','w'))"
  while [ $(pgrep -c -P $$ ) -ge $PAR ]; do sleep 10; done
  nice -n 5 $PY tools/node_init.py --fam $FAM --id x.$TAG.c$CI.$K.$j --classes $SP/$TAG.c$CI.$K.$j.cls.json --from $SRC --warm support --rss_gb 6 < /dev/null > $S/logs/exp_cs_${TAG}_c${CI}_${K}_$j.log 2>&1 &
done
wait; echo FERTIG
