#!/bin/bash
# CPU-Grenze aufheben (F/schranke, 04.10.2026, 21:35; Auftrag: keine CPU-Grenze mehr).  Wartet auf das Ende des laufenden
# Baumtreibers (PID).  Endete er an seinem CPU-Budget (Zeile "CPU-Budget ... erreicht" im Baum-Log), startet ihn
# tools/ft_launch.sh mit denselben Optionen neu, aber ohne Budget (MAX_CPU_H 0); der Treiber setzt die Knoten mit
# open_budget fort.  So entstehen keine verwaisten Schritte (am Budget läuft kein Schritt mehr).
# usage: tools/ft_unbudget.sh FTDIR FAM RID PID [PAR]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$1; FAM=$2; RID=$3; PID=$4; PAR=${5:-2}
LOG=$M/$FT/logs/unbudget_${FAM}_${RID}.log
while kill -0 $PID 2>/dev/null; do sleep 60; done
if tail -5 $M/$FT/logs/tree_${FAM}_${RID}.log | grep -q "CPU-Budget"; then
  echo "$(date +%H:%M) Treiber $PID am CPU-Budget beendet: Neustart ohne Grenze (par $PAR)" >> $LOG
  FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 $M/tools/ft_launch.sh $FAM $RID $PAR 0 >> $LOG 2>&1
else
  echo "$(date +%H:%M) Treiber $PID beendet, nicht am Budget: kein Neustart ($(tail -1 $M/$FT/logs/tree_${FAM}_${RID}.log))" >> $LOG
fi
