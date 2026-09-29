#!/bin/bash
# Hetzner-Server (32 vCPU): gebundene Familien f=10 c=2 und c=1, 2 Ströme à NP Worker.
# c=2 läuft nach CLOUD_DECISION Nachtrag 6 (B) mit EARLY_SPLIT=0.25; c=1 mit Nachtrag-4-Standard.
cd /root/s17/local
. .venv/bin/activate
export KLEDDAMAG_SRC=/root/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
NP=${NP:-15}
EARLY_SPLIT=0.25 ./tbnb_queue_local.sh $NP 10:2 &
./tbnb_queue_local.sh $NP 10:1 &
wait
echo "$(date) ALL DONE"
