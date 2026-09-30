#!/bin/bash
# Hetzner-Server (48 vCPU): alle offenen Familien außer f10_c3/c4 (Mac) nach Übernahme von Cloud und f=7-Session (30.09.2026).
# Ströme laufen parallel, jede Familie nur einmal gleichzeitig; eine Queue arbeitet ihre Familien nacheinander ab.
cd /root/s17/local
. .venv/bin/activate
export KLEDDAMAG_SRC=/root/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03 CG_GAP=0.12 CG_GAP_MIN=-0.01 LP_TUNE=1   # M6 + M10 (Runde-2-Regel, LP_TUNE)
NP_BIG=${NP_BIG:-8}; NP=${NP:-6}   # 48 vCPU (Rescale 30.09.)
./tbnb_queue_local.sh $NP_BIG 10:1 &
./tbnb_queue_local.sh $NP_BIG 10:2 &
./tbnb_queue_local.sh $NP 6:4 6:3 6:2 6:1 &   # 6:0 auf s17b
./tbnb_queue_local.sh $NP 9:3 9:2 9:1 &   # 9:0 auf s17b; 9:4 eigener Strom (s.u.)
# f11_c3 zuletzt: Wurzelfälle r.1/r.2 enthalten eine Beinahe-Packung (CHAINFIX Nachtrag 2 §7.4), die das LP nicht schließt
./tbnb_queue_local.sh $NP 11:2 11:1 11:3 &   # 11:0 auf s17b
./tbnb_queue_local.sh $NP 10:0 8:0 &
./tbnb_queue_local.sh 4 9:4 &   # f9_c4 wieder aufgenommen mit CG (M6), Kopf r.0.7.7.1.0.4.4.4.4.3.2.0 zurückgesetzt
# COARSE_FAR: Standard 0.05 (CHAINFIX Nachtrag 2 §7.1 nimmt die Empfehlung 100 zurück)
# f=7 (aus cloud-f7-results) erst nach Nachholen von Satzblatt-Prune und Kettenfix-Köpfen: Marker f7_ready
[ -f f7_ready ] && ./tbnb_queue_local.sh $NP 7:3 7:2 7:1 &   # 7:0 auf s17b; 7:4 ANGEHALTEN (M8: r.0.6.4.2 entartet, CG-resistent; nichts prunen)
wait
echo "$(date) ALL DONE"
