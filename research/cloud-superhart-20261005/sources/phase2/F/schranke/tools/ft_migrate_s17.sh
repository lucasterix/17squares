#!/bin/bash
# Teilungsbaum schonend vom Mac nach s17 verschieben (F/schranke, 04.10.2026, 23:10; Übernahme).  s17 trägt dieselben Pfade.
# 1. STOP_TREES im Baumverzeichnis: der Mac-Treiber startet keine neuen Schritte mehr, laufende rechnen zu Ende, dann endet
#    er (Knoten in Runden gehen auf pending, ihre fertigen Runden bleiben als Zustände); Blattprüfschleife des Baums beenden.
# 2. warten, bis Treiber und laufende Prüfungen des Baums fertig sind; 3. Baumverzeichnis nach s17 kopieren;
# 4. auf s17 Treiber (ohne CPU-Grenze, par PAR) und Blattprüfschleife starten; 5. Rückabgleich und Wächter umstellen.
# Die Übernahme auf dem Mac (ft_autmerge.sh) bleibt; sie liest das Baumzertifikat aus der zurückgeholten Kopie.
# usage: tools/ft_migrate_s17.sh FTDIR FAM RID PAR
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$1; FAM=$2; RID=$3; PAR=${4:-4}
cd $M || exit 1
LOG=$M/tmp/rr_lib/queue.log
touch $M/$FT/STOP_TREES
pkill -f "tools/ft_certloop.sh $FT $FAM $RID" 2>/dev/null
echo "$(date +%H:%M) $FAM $RID: Umzug nach s17 eingeleitet (STOP_TREES, laufende Schritte rechnen zu Ende)" >> $LOG
while pgrep -f "$FT/tools/tree_driver.py $FAM $RID" > /dev/null || pgrep -f "tools/cert_root.sh $M/$FT/" > /dev/null; do sleep 30; done
rsync -a --exclude 'slots/*.lock' --exclude STOP_TREES $M/$FT s17:$M/ || { echo "$(date +%H:%M) $FAM $RID: rsync nach s17 fehlgeschlagen" >> $LOG; exit 1; }
ssh -o BatchMode=yes s17 "cd $M && rm -f $FT/STOP_TREES && FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 tools/ft_launch.sh $FAM $RID $PAR 0 && (nohup tools/ft_certloop.sh $FT $FAM $RID 2 > /dev/null 2>&1 &)" >> $LOG 2>&1
# Rückabgleich: s17_sync mit allen s17-Bäumen aus tmp/watch_trees.txt neu starten; Wächter-Liste umstellen
sed -i '' -E "s#^mac $FT $FAM $RID\$#s17 $FT $FAM $RID#" $M/tmp/watch_trees.txt
pkill -f "tools/s17_sync.sh" 2>/dev/null
nohup $M/tools/s17_sync.sh $(awk '$1 == "s17" {print $2}' $M/tmp/watch_trees.txt) > /dev/null 2>&1 &
echo "$(date +%H:%M) $FAM $RID: Baum $FT läuft auf s17 (par $PAR, ohne CPU-Grenze); Rückabgleich und Wächter umgestellt" >> $LOG
