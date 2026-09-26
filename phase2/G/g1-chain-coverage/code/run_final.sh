#!/bin/zsh
# final sequence (one heavy process at a time): stop part 2 at its next checkpoint, adversarial radii, gamma sweep, analysis, docs
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage
cd $D
n0=11999
until [ "$(tail -1 logs/paths_part2.log | cut -d/ -f1)" -gt "$n0" ]; do sleep 2; done
pkill -f "eval_all.py paths runs/paths_part2.npz"; sleep 2
echo "part2 stopped at $(tail -1 logs/paths_part2.log) $(date)"
$PY code/analyze2.py > logs/analyze2_pre.log 2>&1
TR=$($PY -c "import json;e=json.load(open('runs/final_summary.json'))['transit']['examples'];print(','.join(str(x) for x in e[:4]))")
echo "transit examples: $TR"
$PY code/adv_type2.py 1,2,3,5,6,7,8,9,11,12,13,16 0 adv_type2 > logs/adv_type2.log 2>&1
echo "adv rob done $(date)"
$PY code/adv_type2.py 0,1,4,6 1 adv_type2_robx_basins > logs/adv_type2_robx_basins.log 2>&1
$PY code/adv_type2.py p:$TR 1 adv_type2_robx_transit > logs/adv_type2_robx_transit.log 2>&1
echo "adv robx done $(date)"
$PY code/gamma_sweep.py > logs/gamma_sweep.log 2>&1
echo "gamma sweep done $(date)"
