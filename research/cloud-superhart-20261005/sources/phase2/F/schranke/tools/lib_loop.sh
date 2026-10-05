#!/bin/bash
# Globale Spaltenbibliothek regelmäßig neu bauen (F/schranke, 05.10.2026, 03:10; Übernahme).  Die acht Wurzelschlüsse 03./04.10.
# liefen mit Bibliotheken, die alle 3-4 h neu gebaut wurden; danach 16 h nicht mehr.  Alle LIB_EVERY Sekunden (Standard 7200):
# tmp/lib/rebuild_all.sh (alle Zustandsverzeichnisse inkl. der Bäume; s17-Bäume aus der zurückgeholten Kopie), danach atomar
# nach s17 (all_active.pkl.new -> mv).  Laufende Runden behalten die alte Datei, neue Runden laden die neue.
# Stopp über die Datei STOP_LIBLOOP.  usage: tools/lib_loop.sh
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M || exit 1
while [ ! -f $M/STOP_LIBLOOP ]; do
  nice -n 10 tmp/lib/rebuild_all.sh
  rsync -a tmp/lib/all_active.pkl s17:$M/tmp/lib/all_active.pkl.new && ssh -o BatchMode=yes s17 "mv $M/tmp/lib/all_active.pkl.new $M/tmp/lib/all_active.pkl" \
    && echo "$(date +%H:%M) Bibliothek neu: $(tail -2 tmp/lib/rebuild.log | head -1 | cut -c1-110); auf s17" >> tmp/rr_lib/queue.log
  sleep ${LIB_EVERY:-7200}
done
