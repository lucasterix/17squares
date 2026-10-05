#!/bin/bash
# Wie launch_driver.sh, aber für einen beliebigen der drei Zielbäume (Cloud, 05.10.2026; Kontrollmessungen).
# usage: launch_driver_tree.sh TREE FAM RID PREFIX PAR [Treiber-Optionen]
W=/home/user/17squares/research/cloud-superhart-20261005/work
source $W/pilot/pilot_env.sh
TREE=$1; FAM=$2; RID=$3; PREFIX=$4; PAR=$5; shift 5
cloud_use_tree $TREE || exit 2
mkdir -p $S/logs $S/slots $S/tmp; [ -f $S/slots/NSLOTS ] || echo $PAR > $S/slots/NSLOTS
cp -n $S/state/tree_${FAM}_${RID}.json $W/pilot/tree_${FAM}_${RID}.snapshot.json
nohup nice -n 5 $PY $S/tools/tree_driver.py $FAM $RID --only "$PREFIX" "$@" --slots $PAR --par $PAR --rss_gb 6 --max_nodes 2000 --max_cpu_h 0 \
  --root_rounds 1 --root_gain -1 --node_rounds 20 --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support \
  --tilt_first --sib_warm < /dev/null > $S/logs/pilot_driver_$(date -u +%H%M%S).out 2>&1 &
echo "$! tree_driver $FAM $RID --only $PREFIX $* par $PAR $(date -u +%H:%M:%S)" | tee -a $W/pilot/pids.txt
