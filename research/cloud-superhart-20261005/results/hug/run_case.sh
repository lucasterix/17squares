#!/bin/bash
# Hug-Wandfall-LP (NUMERISCH, Suche): run_case.sh TREE STATE.pkl TAG COUNTS_JSON [weitere Optionen]
W=/home/user/17squares/research/cloud-superhart-20261005/work
TREE=$1; ST=$2; TAG=$3; CNT=$4; shift 4
source $W/env.sh; cloud_use_tree $TREE
export TB_WIDTHS=1/1500 THM_LIBS=0
cd $S
nohup nice -n 5 $PY $W/hug/tools/physical_hug_lp.py $ST --counts "$CNT" --tag $TAG "$@" < /dev/null > $W/hug/logs/$TAG.log 2>&1 &
echo "$! HUG-LP $TREE $TAG $(date -u +'%m-%d %H:%M:%S')" | tee -a $W/prod/pids.txt
