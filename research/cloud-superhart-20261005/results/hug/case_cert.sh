#!/bin/bash
# Export + exakte Prüfung (Python und JS) EINES Hug-Wandfalls (Cloud-Lauf 06.10.2026).
# usage: case_cert.sh TREE TAG OUTDIR     (Zustand $S/state/TAG.pkl aus physical_hug_lp.py)
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; TAG=$2; OUT=$3
source $W/env.sh; cloud_use_tree $TREE; mkdir -p $OUT
TIMEFORMAT='%U %S'
{ time S=$S $PY $W/hug/tools/export_physical.py $S/state/$TAG.pkl $OUT/$TAG.json > $OUT/${TAG}_export.log 2>&1 ; } 2> $OUT/${TAG}_t_export || { echo "$TAG EXPORT-FEHLER"; exit 4; }
{ time S=$S nice -n 5 $PY $W/hug/tools/verify_physical_profile.py $OUT/$TAG.json $KLEDDAMAG_SRC/../certificate.json > $OUT/${TAG}_py.json 2> $OUT/${TAG}_py.err ; } 2> $OUT/${TAG}_t_py &
{ time nice -n 5 node $W/hug/tools/verify_physical.js $OUT/$TAG.json $OUT/${TAG}_js.json > $OUT/${TAG}_js.log 2>&1 ; } 2> $OUT/${TAG}_t_js &
wait
python3 -c "
import json
p=json.load(open('$OUT/${TAG}_py.json')); j=json.load(open('$OUT/${TAG}_js.json'))
print('$TAG', p['status'], j['status'], p['surplus'], j['surplus'], p['certificate_sha256']==j['certificate_sha256'])"
