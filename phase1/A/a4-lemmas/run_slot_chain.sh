#!/bin/zsh
# a4-lemmas: full SLOT chain at radius $1 (FLOAT B&B): single-square exclusion+capacity, clusters, arc consistency, SAT validity
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4-lemmas
$P slot_bb.py $1 0.01 > slot_bb_$1_0.01.log 2>&1; e1=$?
$P slot_step3.py slot_bb_cells_rho$1_leaf0.01.npz > slot_step3_rho$1.log 2>&1; e2=$?
$P slot_step3b.py slot_bb_cells_rho$1_leaf0.01.npz $1 0.01 1 > slot_step3b_rho$1_g0.01.log 2>&1; e3=$?
$P slot_step3c.py slot_bb_cells_rho$1_leaf0.01_step3b_g0.01_cells.npz $1 > slot_step3c_rho$1_g0.01.log 2>&1; e4=$?
echo "rho=$1 exit codes: bb=$e1 clusters=$e2 arc=$e3 sat=$e4" | tee slot_chain_rho$1.log
