#!/bin/bash
# Experiment-Start-LP (nur Suche/NUMERISCH): exp_node.sh TREE FAM ID CLASSFILE SRCPKL LOGNAME
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; FAM=$2; ID=$3; CLS=$4; SRC=$5; LOG=$6
source $W/prod/prod_env.sh $TREE || exit 2
cd $S
nohup nice -n 5 $PY tools/node_init.py --fam $FAM --id $ID --classes $CLS --from $SRC --warm support --rss_gb 6 < /dev/null > $S/logs/$LOG 2>&1 &
echo "$! EXP node_init $FAM $ID $(date -u +'%m-%d %H:%M:%S')" | tee -a $W/prod/pids.txt
