#!/bin/bash
# Hetzner-Server (32 vCPU): gebundene Familien f=10 c=2 und c=1, 2 Ströme à NP Worker.
# Beide Familien mit Standard EARLY_SPLIT=0.05 (Nachtrag 7: Vorgabe B aus Nachtrag 6 entfällt).
cd /root/s17/local
. .venv/bin/activate
export KLEDDAMAG_SRC=/root/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export COARSE_FAR=100   # CLOUD_DECISION Nachtrag 14: feine Kette vor jeder Teilung
NP=${NP:-15}
./tbnb_queue_local.sh $NP 10:2 &
./tbnb_queue_local.sh $NP 10:1 &
wait
echo "$(date) ALL DONE"
