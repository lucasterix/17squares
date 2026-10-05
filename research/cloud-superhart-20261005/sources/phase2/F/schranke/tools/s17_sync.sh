#!/bin/bash
# Abgleich s17 -> Mac (F/schranke, 04.10.2026, 21:35; Übernahme).  s17 trägt dieselben Pfade wie der Mac (Spiegel von
# F/schranke, venv- und Kleddamag-Pfad), deshalb gelten Baumdateien und Zustände ohne Umschreiben auf beiden Rechnern.
# Holt alle SYNC_EVERY Sekunden (Standard 600) state, certs und logs der genannten Baumverzeichnisse von s17, ohne --delete.
# Stopp über die Datei STOP_S17SYNC.  usage: tools/s17_sync.sh FTDIR [FTDIR ...]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M || exit 1
while [ ! -f $M/STOP_S17SYNC ]; do
  for d in "$@"; do
    rsync -a -e "ssh -o BatchMode=yes -o ConnectTimeout=20" s17:$M/$d/state s17:$M/$d/certs s17:$M/$d/logs $M/$d/ \
      2>> $M/logs/s17_sync.err || echo "$(date +%H:%M) $d: rsync Fehler $?" >> $M/logs/s17_sync.err
  done
  date '+%Y-%m-%d %H:%M:%S' > $M/tmp/s17_sync.last
  sleep ${SYNC_EVERY:-600}
done
