#!/bin/bash
# Wurzelkette -> Teilungsbaum (F/schranke, 04.10.2026): wartet auf das Ende der Kette (Bash-PID; vorher stopchain setzen),
# und setzt, falls die letzte Runde nicht ausgeschlossen hat, mit dem neuesten Zustand als Wurzel einen Baum in FTDIR auf
# (tools/ft_seed.py, Treiber ohne --band_fast über tools/ft_launch.sh, Blattprüfung tools/ft_certloop.sh).
# FTDIR/env.sh muss die aktuellen Einstellungen tragen.  usage: tools/ft_from_chain.sh BASHPID FAM RID FTDIR [PAR] [MAX_CPU_H]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M
PID=$1; FAM=$2; RID=$3; FT=$4; PAR=${5:-2}; MAXH=${6:-20}
while kill -0 $PID 2>/dev/null; do sleep 30; done
rm -f $M/tmp/rr_lib/stopchain_${FAM}_${RID}
k=$(ls $M/tmp/rr_lib/${FAM}_${RID}_PR*L.pkl 2>/dev/null | sed -E 's/.*_PR([0-9]+)L\.pkl/\1/' | sort -n | tail -1)
if grep -q " $FAM $RID PR${k}L excluded" $M/tmp/rr_lib/summary.txt; then
  echo "$(date +%H:%M) $FAM $RID: PR${k}L ausgeschlossen, kein Baum" >> $M/tmp/rr_lib/queue.log; exit 0
fi
source $M/$FT/env.sh
$PY tools/ft_seed.py $FAM $RID $M/$FT $M/state/${FAM}_${RID}_s0.pkl $M/tmp/rr_lib/${FAM}_${RID}_PR${k}L.pkl >> $M/$FT/logs/seed_${FAM}_${RID}.log 2>&1 || {
  echo "$(date +%H:%M) $FAM $RID: Säen fehlgeschlagen" >> $M/tmp/rr_lib/queue.log; exit 1; }
FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 $M/tools/ft_launch.sh $FAM $RID $PAR $MAXH >> $M/$FT/logs/seed_${FAM}_${RID}.log 2>&1
nohup $M/tools/ft_certloop.sh $FT $FAM $RID 1 > /dev/null 2>&1 &
echo "$(date +%H:%M) $FAM $RID: Teilungsbaum in $FT ab PR${k}L gestartet" >> $M/tmp/rr_lib/queue.log
