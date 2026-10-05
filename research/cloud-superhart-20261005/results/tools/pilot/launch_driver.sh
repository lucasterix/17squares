#!/bin/bash
# Pilotlauf des Baumtreibers (Cloud, 05.10.2026) auf der EIGENEN Kopie des Baums f10_c3 r.2, beschränkt auf PREFIX.
# Optionen wie der letzte Produktionsstart (tools/restart_driver.sh -> ft_launch.sh, 05.10. 03:00): --root_rounds 1 --root_gain -1
# --node_rounds 20 --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support --tilt_first --sib_warm (ohne --band_fast).
# usage: launch_driver.sh PREFIX PAR [--i0_only]
W=/home/user/17squares/research/cloud-superhart-20261005/work
source $W/pilot/pilot_env.sh
PREFIX=$1; PAR=$2; shift 2
cd $S
nohup nice -n 5 $PY $S/tools/tree_driver.py f10_c3 r.2 --only "$PREFIX" "$@" --slots $PAR --par $PAR --rss_gb 6 --max_nodes 2000 --max_cpu_h 0 \
  --root_rounds 1 --root_gain -1 --node_rounds 20 --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support \
  --tilt_first --sib_warm < /dev/null > $S/logs/pilot_driver_$(date -u +%H%M%S).out 2>&1 &
echo "$! tree_driver f10_c3 r.2 --only $PREFIX $* par $PAR $(date -u +%H:%M:%S)" | tee -a $W/pilot/pids.txt
