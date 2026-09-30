#!/bin/bash
# Workstation (Linux / WSL2 Ubuntu): gebundene Familien f=8, c=4,3,2,1 (CLOUD_DECISION.md Nachtrag 2).
# Der Mac rechnet f=10. Ergebnisse gehen auf den Branch local-results-ws, gepusht wird, wenn eine Familie fertig ist.
# Start:  nohup ./ws_run.sh > ws_wrapper.log 2>&1 &      Live-Anzeige:  ./status.sh
set -u
shopt -s nullglob
cd "$(dirname "$0")"
PHYS=$(( $(nproc --all) / 2 ))                 # physische Kerne (SMT)
NP=${NP:-$(( (PHYS - 1) / 2 ))}                # Worker pro Strom, 2 Ströme
[ "$NP" -lt 1 ] && NP=1
echo "$(date) Start, 2 Ströme mit je $NP Workern  (Live-Anzeige: ./status.sh)"

if [ ! -d .venv ]; then
  python3 -m venv .venv && . .venv/bin/activate && pip install -q --upgrade pip numpy scipy numba highspy
else
  . .venv/bin/activate
fi
python -c "import numpy, scipy, numba, highspy" || { echo "Python-Pakete fehlen"; exit 1; }

export KLEDDAMAG_SRC=${KLEDDAMAG_SRC:-$HOME/s17/kleddamag/bounds/4.66001/global_src}
sha256sum "$KLEDDAMAG_SRC/../certificate.json" | grep -q '^280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5' \
  || { echo "certificate.json Prüfsumme falsch - Abbruch"; exit 1; }
# Spaltengenerierung für entartete Knoten (M6, 30.09.): eine CG-Runde, wie Mac/Server
export CG_ROUNDS=${CG_ROUNDS:-1} CG_GAP=${CG_GAP:-0.12} CG_GAP_MIN=${CG_GAP_MIN:--0.01}
# Worker nach jedem Knoten ersetzen (Speicher wächst sonst über viele Knoten auf bis 3,8 GB), Ergebnisse unverändert
export MAX_TASKS_PER_CHILD=${MAX_TASKS_PER_CHILD:-1}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1

git config user.name >/dev/null || git config user.name "17squares workstation"
git config user.email >/dev/null || git config user.email "workstation@17squares.local"
git checkout -B local-results-ws

./tbnb_queue_local.sh $NP 8:4 8:2 &
./tbnb_queue_local.sh $NP 8:3 8:1 &

push_done() {
  # lib/*.cg.json: extra point orbits of CG library entries (tbnb_cg.py), needed by tbnb_certify.py (nullglob: none -> dropped)
  git add -- tbnb_f8_c*/root.json tbnb_f8_c*/events.jsonl tbnb_f8_c*/lib/*.npy tbnb_f8_c*/lib/*.cg.json tbnb_f8_c*/mincache_*.jsonl log_tbnb_f8_c*.txt log_tbnb_queue_local.txt
  git diff --cached --quiet || { git commit -q -m "ws: tied family $1" && git push -q -u origin local-results-ws && echo "$(date) pushed $1"; }
}
seen=0; last_backup=$(date +%s)
BACKUP_EVERY=${BACKUP_EVERY:-7200}             # Sicherungsstand alle 2 h pushen (Fortsetzung auf anderem Rechner)
while pgrep -f "tbnb_queue_local.sh $NP 8:" >/dev/null; do
  sleep 120
  if [ $(( $(date +%s) - last_backup )) -ge "$BACKUP_EVERY" ]; then last_backup=$(date +%s); push_done "Sicherungsstand $(date +%d.%m.\ %H:%M)"; fi
  n=$(grep -c " END " log_tbnb_queue_local.txt 2>/dev/null); n=${n:-0}
  if [ "$n" -gt "$seen" ]; then seen=$n; push_done "$(grep ' END ' log_tbnb_queue_local.txt | tail -1 | awk '{print $3}') finished"; fi
done
push_done "f=8 queue finished"
echo "$(date) DONE"
