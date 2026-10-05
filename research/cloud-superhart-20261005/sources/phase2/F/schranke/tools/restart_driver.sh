#!/bin/bash
# Baumtreiber mit aktuellem Code neu starten (F/schranke, 05.10.2026, 03:00; Übernahme).  Läuft auf dem Rechner des Baums.
# Parallelität aus der Kommandozeile des laufenden Treibers (oder PAR); laufende Schritte rechnen weiter, der neue Treiber
# wartet auf sie (tree_driver.inflight), nichts wird doppelt gerechnet.  usage: tools/restart_driver.sh FTDIR FAM RID [PAR]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M || exit 1
FT=$1; FAM=$2; RID=$3
PID=$( (ps -eo pid=,args= 2>/dev/null || ps -axo pid=,args=) | awk -v pat="$FT/tools/tree_driver.py $FAM $RID" 'index($0, pat) && $0 !~ /awk|bash -c|restart_driver/ {print $1}')
PAR=${4:-$(ps -o args= -p $PID 2>/dev/null | sed -E 's/.*--par ([0-9]+).*/\1/')}; PAR=${PAR:-3}
[ -n "$PID" ] && kill $PID; sleep 2
FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 tools/ft_launch.sh $FAM $RID $PAR 0
