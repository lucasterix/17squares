#!/bin/bash
# Produktionsstart eines Baumtreibers (Cloud-Lauf): Optionen wie der letzte Produktionsstart der Quelle (restart_driver.sh ->
# ft_launch.sh, 05.10. 03:00), Treiber-Laufkopie mit dokumentiertem Patch (results/tools/pilot/tree_driver_cloud.patch).
# usage: prod_launch.sh TREE FAM RID PAR [weitere Treiber-Optionen]
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; FAM=$2; RID=$3; PAR=$4; shift 4
source $W/prod/prod_env.sh $TREE || exit 2
mkdir -p $S/logs $S/slots $S/tmp
[ -f $S/slots/NSLOTS ] || echo 1 > $S/slots/NSLOTS
[ -f $W/pilot/tree_${FAM}_${RID}.snapshot.json ] || cp $S/state/tree_${FAM}_${RID}.json $W/pilot/tree_${FAM}_${RID}.snapshot.json
cd $S
nohup nice -n 5 $PY $S/tools/tree_driver.py $FAM $RID --only $RID "$@" --slots $PAR --par $PAR --rss_gb 6 --max_nodes 4000 --max_cpu_h 0 \
  --root_rounds 1 --root_gain -1 --node_rounds 20 --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support \
  --tilt_first --sib_warm < /dev/null > $S/logs/prod_driver_$(date -u +%m%d_%H%M%S).out 2>&1 &
echo "$! PROD tree_driver $FAM $RID $* par $PAR $(date -u +'%m-%d %H:%M:%S')" | tee -a $W/prod/pids.txt
