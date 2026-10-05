#!/bin/bash
# Experiment (NUMERISCH): Start-LPs aller Kinder einer gewöhnlichen t-Teilung einer Klasse, höchstens PAR gleichzeitig.
# usage: exp_midsplit.sh TREE FAM TREEJSON NODE CLASSIDX K PAR
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; FAM=$2; TJ=$3; NODE=$4; CI=$5; K=$6; PAR=$7
SP=/tmp/claude-0/-home-user-17squares/5fe75839-5d11-5d65-8612-2c55919a4dc0/scratchpad/ms
source $W/prod/prod_env.sh $TREE || exit 2
cd $S
$PY - "$TJ" "$NODE" "$SP" <<'PY'
import json,sys
tj,node,sp=sys.argv[1:4]
nd=json.load(open('state/'+tj))['nodes'][node]
json.dump(nd['classes'],open('%s/%s.cls.json'%(sp,node),'w'))
src=nd.get('final_state') or nd.get('src_state'); src='state/'+src.split('/')[-1]
open('%s/%s.src'%(sp,node),'w').write(src)
PY
$PY tools/node_ops.py children_split --fam $FAM --id x.$NODE.m$K --classes $SP/$NODE.cls.json --split "[$CI,\"t\",$K]" > $SP/$NODE.m$K.split.json
SRC=$S/$(cat $SP/$NODE.src)
n=$($PY -c "import json;print(len(json.load(open('$SP/$NODE.m$K.split.json'))['children']))")
for ((j=0;j<n;j++)); do
  $PY -c "import json;d=json.load(open('$SP/$NODE.m$K.split.json'));json.dump(d['children'][$j]['classes'],open('$SP/$NODE.m$K.$j.cls.json','w'))"
  while [ $(pgrep -c -P $$ ) -ge $PAR ]; do sleep 10; done
  nice -n 5 $PY tools/node_init.py --fam $FAM --id x.$NODE.m$K.$j --classes $SP/$NODE.m$K.$j.cls.json --from $SRC --warm support --rss_gb 6 < /dev/null > $S/logs/exp_ms_${NODE}_m${K}_$j.log 2>&1 &
done
wait
echo FERTIG
