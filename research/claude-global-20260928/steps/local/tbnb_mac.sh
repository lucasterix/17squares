#!/bin/zsh
# Mac: gebundene Familien f=10 (CLOUD_DECISION.md Nachtrag 2), zwei Ströme; Push nur wenn eine Familie fertig ist
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
source .venv/bin/activate
G=/Library/Developer/CommandLineTools/usr/bin/git
export KLEDDAMAG_SRC=~/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
export CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03 CG_GAP=0.12 CG_GAP_MIN=-0.01 LP_TUNE=1   # M6 + M10 (Runde-2-Regel, LP_TUNE)
NP=${NP:-1}
caffeinate -i ./tbnb_queue_local.sh $NP 10:4 &   # c=2 läuft auf dem Hetzner-Server
caffeinate -i ./tbnb_queue_local.sh $NP 10:3 &   # c=1 läuft auf dem Hetzner-Server
push_done() {
  # lib/*.cg.json: extra point orbits of CG library entries (tbnb_cg.py), needed by tbnb_certify.py (null_glob: none -> dropped)
  $G add -- tbnb_f10_c*/root.json tbnb_f10_c*/events.jsonl tbnb_f10_c*/lib/*.npy tbnb_f10_c*/lib/*.cg.json log_tbnb_f10_c*.txt log_tbnb_queue_local.txt
  $G diff --cached --quiet || { $G commit -q -m "local: tied family $1" && $G push -q origin local-results && echo "$(date) pushed $1"; }
}
seen=0
while pgrep -f "tbnb_queue_local.sh $NP 10:" >/dev/null; do
  sleep 120
  n=$(grep -c " END " log_tbnb_queue_local.txt 2>/dev/null); n=${n:-0}
  if [ "$n" -gt "$seen" ]; then seen=$n; push_done "$(grep ' END ' log_tbnb_queue_local.txt | tail -1 | awk '{print $3}') finished"; fi
done
push_done "f=10 queue finished"
echo "$(date) DONE"
