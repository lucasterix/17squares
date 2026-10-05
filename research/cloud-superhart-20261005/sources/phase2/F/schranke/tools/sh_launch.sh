#!/bin/bash
# Schatten-Bäume auf dem Mac (F/schranke, 03.10.2026): Baum in sh1/ (eigener Zustand, Logs, Plätze; code/data/tools verlinkt),
# Umgebung sh1/env.sh mit SHADOW_LIB (Strahl-Schatten in allen LP-Schritten).  Wurzelzustände (s0, PRk) aus state/ kopiert;
# weitere Wurzelrunden laufen mit Schatten, danach Band-Gitter an der Wurzel (wie bf3).
# usage: tools/sh_launch.sh FAM RID [GRID] [PAR]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke; B=$M/${SHDIR:-sh1}
FAM=$1; RID=$2; GRID=${3:-int:36}; PAR=${4:-3}
source $B/env.sh
cd $B
for f in $M/state/${FAM}_${RID}_s0.pkl $M/state/${FAM}_${RID}_PR*.pkl; do [ -f "$f" ] && [ ! -f $B/state/$(basename $f) ] && cp -p "$f" $B/state/; done
nohup nice -n 5 $PY $B/tools/tree_driver.py $FAM $RID --slots 3 --par $PAR --rss_gb 6 --max_nodes 400 --root_rounds ${ROOT_ROUNDS:-9} --node_rounds 6 \
    --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support --tilt_first --band_fast --sib_warm --grid "$GRID" \
    < /dev/null > $B/logs/treedrv_${FAM}_${RID}.out 2>&1 &
echo "$! $FAM $RID $(date +%H:%M)" >> $B/pids.txt; echo "gestartet $FAM $RID (PID $!)"
