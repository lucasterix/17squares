#!/bin/bash
# Workstation: Dashboard + f=8-Rechnung starten (idempotent) und im Vordergrund bleiben, damit WSL nicht anhält.
# Wird von der Windows-Aufgabe "S17 Workstation" bei der Anmeldung gestartet (siehe WORKSTATION.md).
cd "$(dirname "$0")"
PY=.venv/bin/python3
export NP=${NP:-6}                     # Worker pro Strom (2 Ströme); WSL-Speicher: %USERPROFILE%.wslconfig memory=22GB
if ! pgrep -f "dashboard/server.py" >/dev/null; then
  nohup $PY dashboard/server.py 8717 >> dashboard.log 2>&1 < /dev/null &
fi
if ! pgrep -f "ws_run.sh" >/dev/null && ! pgrep -f "tbnb.py tbnb_f8_" >/dev/null; then
  nohup ./ws_run.sh >> ws_wrapper.log 2>&1 < /dev/null &
fi
# offen bleiben, solange Rechnung oder Dashboard laufen
while pgrep -f "ws_run.sh|tbnb.py tbnb_f8_|dashboard/server.py" >/dev/null; do sleep 60; done
