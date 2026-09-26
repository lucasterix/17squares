#!/bin/zsh
# sequential follow-up jobs after box_driver (one heavy process at a time)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage
cd $D
while pgrep -f "box_driver.py" >/dev/null; do sleep 5; done
echo "start follow-up $(date)"
G1_B1_V2=1 $PY code/eval_all.py basins runs/basins.npz > logs/basins_v2.log 2>&1
G1_B1_V2=1 $PY code/eval_all.py catalogue runs/catalogue.npz > logs/catalogue_v2.log 2>&1
echo "basins+catalogue done $(date)"
$PY code/b1v2_sample.py 4000 > logs/b1v2_sample.log 2>&1
echo "b1v2 sample done $(date)"
$PY code/supp_part1.py 2000 > logs/supp_part1.log 2>&1
echo "supp part1 done $(date)"
G1_RANDOM_ORDER=1 G1_PRIORITY_LMIN=0.005 G1_SKIP_B1=1 G1_FULL_SWEEPS=10 $PY code/eval_all.py paths runs/paths_part2.npz 13500 113592 > logs/paths_part2.log 2>&1
echo "part2 finished $(date)"
