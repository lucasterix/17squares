#!/bin/bash
# Je Rechner: alle 10 min tools/root_watch.py (Wurzelbäume: Neustart toter Treiber, Problemliste).  usage: ENVSH=... WATCH_HOST=s17 tools/root_watch_loop.sh
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
while true; do
  $PY tools/root_watch.py --host "${WATCH_HOST:?}" > logs/root_watch_last.txt 2>&1
  [[ -f STOP_ROOTWATCH ]] && break
  sleep 600
done
