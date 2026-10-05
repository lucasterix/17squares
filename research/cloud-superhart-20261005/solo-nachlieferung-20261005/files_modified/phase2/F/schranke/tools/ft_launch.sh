#!/bin/bash
# Schneller Baum auf dem Mac (F/schranke/ft1, 03.10.2026): wie die Produktionsbäume (gewöhnliche Teilungen, Regel-Blätter,
# exakt prüfbar), aber Spaltenpool in Knoten und Runden (NODE_POOL, RR_POOL), Zeilen-Purge und früher Rundenabbruch
# (ft1/env.sh).  Wurzelzustände (s0, PRk) liegen in ft1/state.
# usage: tools/ft_launch.sh FAM RID [PAR] [MAX_CPU_H]   (04.10.: BAND_FAST=0 -> ohne --band_fast, Kinder erst mit Runden;
#        05.10. 15:30: PREFER=P1,P2 -> --prefer, Knoten unter diesen Präfixen zuerst; 22:45: SKIP=P -> --skip, nicht starten)
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke; B=$M/${FTDIR:-ft1}
FAM=$1; RID=$2; PAR=${3:-2}; MAXH=${4:-40}
source $B/env.sh
cd $B
nohup nice -n 5 $PY $B/tools/tree_driver.py $FAM $RID --slots ${SLOTS:-3} --par $PAR --rss_gb 6 --max_nodes 2000 --max_cpu_h $MAXH \
    --root_rounds ${ROOT_ROUNDS:-30} --root_gain ${ROOT_GAIN:-0.004} --node_rounds 20 --node_gain 0.003 --node_maxgap 1.0 \
    --shallow_first 4 --adaptive --warm support --tilt_first $([ "${BAND_FAST:-1}" = 1 ] && echo --band_fast) --sib_warm $([ -n "$PREFER" ] && echo --prefer $PREFER) $([ -n "$SKIP" ] && echo --skip $SKIP) \
    < /dev/null > $B/logs/treedrv_${FAM}_${RID}.out 2>&1 &
echo "$! $FAM $RID $(date +%H:%M)" >> $B/pids.txt; echo "gestartet $FAM $RID (PID $!)"
