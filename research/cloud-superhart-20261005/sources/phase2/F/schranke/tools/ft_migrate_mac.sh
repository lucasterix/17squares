#!/bin/bash
# Teilungsbaum schonend von s17 auf den Mac verlegen (F/schranke, 05.10.2026, 02:40; Übernahme; Gegenstück zu ft_migrate_s17.sh).
# 1. auf s17 STOP_TREES im Baumverzeichnis: der Treiber startet keine neuen Schritte, laufende rechnen zu Ende, dann endet er;
#    Blattprüfschleife des Baums auf s17 beenden.  2. warten, bis Treiber und laufende Prüfungen des Baums auf s17 fertig sind.
# 3. Baumverzeichnis von s17 auf den Mac kopieren (gleiche Pfade).  4. auf dem Mac Treiber (ohne CPU-Grenze, par PAR) und
#    Blattprüfschleife starten.  5. Rückabgleich und Wächter-Liste umstellen.  Die Übernahme (ft_autmerge.sh) läuft auf dem Mac weiter.
# usage: tools/ft_migrate_mac.sh FTDIR FAM RID PAR
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$1; FAM=$2; RID=$3; PAR=${4:-4}
cd $M || exit 1
LOG=$M/tmp/rr_lib/queue.log
S17="ssh -o BatchMode=yes -o ConnectTimeout=20 s17"
$S17 "cd $M && touch $FT/STOP_TREES && for p in \$(ps -eo pid=,args= | awk -v a='tools/ft_certloop.sh $FT $FAM $RID' 'index(\$0, a) && \$0 !~ /awk/ {print \$1}'); do kill \$p; done" || exit 1
echo "$(date +%H:%M) $FAM $RID: Umzug s17 -> Mac eingeleitet (STOP_TREES auf s17)" >> $LOG
while true; do
  n=$($S17 "ps -eo args= | awk -v a='$FT/tools/tree_driver.py $FAM $RID' -v b='tools/cert_root.sh $M/$FT/' '(index(\$0, a) || index(\$0, b)) && \$0 !~ /awk/' | wc -l" 2>/dev/null)
  [ "${n:-1}" = "0" ] && break
  sleep 30
done
rsync -a --exclude 'slots/*.lock' --exclude STOP_TREES s17:$M/$FT $M/ || { echo "$(date +%H:%M) $FAM $RID: rsync von s17 fehlgeschlagen" >> $LOG; exit 1; }
rm -f $M/$FT/STOP_TREES
FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 $M/tools/ft_launch.sh $FAM $RID $PAR 0 >> $LOG 2>&1
nohup $M/tools/ft_certloop.sh $FT $FAM $RID 1 > /dev/null 2>&1 &
sed -i '' -E "s#^s17 $FT $FAM $RID\$#mac $FT $FAM $RID#" $M/tmp/watch_trees.txt
pkill -f "tools/s17_sync.sh" 2>/dev/null
nohup $M/tools/s17_sync.sh $(awk '$1 == "s17" {print $2}' $M/tmp/watch_trees.txt) > /dev/null 2>&1 &
pgrep -f "tools/ft_autmerge.sh $FT $FAM $RID" > /dev/null || nohup $M/tools/ft_autmerge.sh $FT $FAM $RID > /dev/null 2>&1 &
echo "$(date +%H:%M) $FAM $RID: Baum $FT läuft auf dem Mac (par $PAR, ohne CPU-Grenze); Rückabgleich und Wächter umgestellt" >> $LOG
