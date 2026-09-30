#!/bin/bash
# Zweiter Hetzner-Server s17b (Cost-Optimized, 4 geteilte vCPU): die c=0-Familien von f6, f9, f11, f7 nacheinander.
# Diese Familien sind aus den Queues des Hauptservers herausgenommen (keine Doppelrechnung).
cd /root/s17/local
. .venv/bin/activate
export KLEDDAMAG_SRC=/root/s17/kleddamag/bounds/4.66001/global_src
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03 CG_GAP=0.12 CG_GAP_MIN=-0.01 LP_TUNE=1   # M6 + M10 (Runde-2-Regel, LP_TUNE)
NP=${NP:-3}   # 7,7 GB RAM + 8 GB Swap: CG-Worker brauchen bis ~3,5 GB (OOM 30.09. 16:43 bei NP=4 ohne Swap)
./tbnb_queue_local.sh $NP 6:0 9:0 11:0 7:0 &
wait
echo "$(date) ALL DONE"
