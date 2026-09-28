#!/bin/bash
# Workstation (Linux / WSL2 Ubuntu): f=8, Muster mit Ecken (c>=1), nach CLOUD_DECISION.md.
# Der Mac rechnet f=10. Ergebnisse gehen auf den Branch local-results-ws.
# Start:  nohup ./ws_run.sh > ws_wrapper.log 2>&1 &
set -u
cd "$(dirname "$0")"
NPAR=${NPAR:-$(( $(nproc --all) / 2 - 1 ))}   # physische Kerne - 1 (bei SMT)
[ "$NPAR" -lt 1 ] && NPAR=1
echo "$(date) Start, NPAR=$NPAR  (Live-Anzeige: ./status.sh)"

# Python-Umgebung
if [ ! -d .venv ]; then
  python3 -m venv .venv && . .venv/bin/activate && pip install -q --upgrade pip numpy scipy numba highspy
else
  . .venv/bin/activate
fi
python -c "import numpy, scipy, numba, highspy" || { echo "Python-Pakete fehlen"; exit 1; }

# Kleddamag-Quelle prüfen
export KLEDDAMAG_SRC=${KLEDDAMAG_SRC:-$HOME/s17/kleddamag/bounds/4.66001/global_src}
sha256sum "$KLEDDAMAG_SRC/../certificate.json" | grep -q '^280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5' \
  || { echo "certificate.json Prüfsumme falsch - Abbruch"; exit 1; }

export KEEP=keep_orbits_v1.pkl CHECK_SAFETY=1e-4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
rm -f skip_tags.txt   # die Mac-Skipliste (f=8) gilt hier nicht

# Git: eigener Branch
git config user.name >/dev/null || git config user.name "17squares workstation"
git config user.email >/dev/null || git config user.email "workstation@17squares.local"
git checkout -B local-results-ws

# Abbruchregel (CLOUD_DECISION.md Abschnitt 3)
nohup python -u auto_prune.py > auto_prune_ws.log 2>&1 &

# Push-Wächter: nur wenn ein neues Zertifikat vorliegt
(
  shopt -s nullglob
  sleep 120
  while pgrep -f "cover_driver4.py" >/dev/null; do
    sleep 300
    new=$(git ls-files --others --exclude-standard -- 'u*_ucert.json')
    [ -z "$new" ] && continue
    sleep 60
    git add -- u*_ucert.json u*_ucert_pool.json u*_rows.pkl cover4_state_*.json
    git commit -q -m "ws: f=8 new certificate(s): $(echo $new | tr '\n' ' ')" && git push -q -u origin local-results-ws && echo "$(date) pushed: $new"
  done
) > push_watch_ws.log 2>&1 &

python3 -u cover_driver4.py "$NPAR" 8 4 1 > log_cover_ws_c1.txt 2>&1
echo "$(date) driver exit: $?"
sleep 90
shopt -s nullglob
git add -- u*_ucert.json u*_ucert_pool.json u*_rows.pkl cover4_state_*.json log_cover_ws_c1.txt log_cd4_u8_*.txt auto_prune_ws.log
git commit -m "ws: f=8 c>=1 run finished"
git push -u origin local-results-ws
echo "$(date) DONE"
