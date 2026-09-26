#!/bin/bash
# S6 scouting campaign: ONE process at a time (T2 then T1 specs), threads capped at 2.
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout
cd $D/code
echo "start $(date)" >> $D/logs/campaign.log
/usr/bin/time -l $PY run_t2.py $D/runs/t2_ring.jsonl 101 300 prot >> $D/logs/t2.log 2>&1
echo "t2 done $(date)" >> $D/logs/campaign.log
/usr/bin/time -l $PY run_t1.py $D/runs/t1_class.jsonl 202 '25:5:600:mix,20:5:500:mix,15:5:250:mix,20:4:200:mix,20:3:150:mix,30:5:200:mix,20:6:350:blind' >> $D/logs/t1.log 2>&1
echo "t1 done $(date)" >> $D/logs/campaign.log
