#!/bin/bash
# g8: frozen-weight exact tile tables at T_U (>= U) and T_U - 0.002, 6x6 tiles, all 2048 intervals.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g8-occupancy-tiling
for T in 4675530093604551/1000000000000000 4673530093604551/1000000000000000; do
  tag=$(echo $T | cut -c1-7)
  echo "start $T $(date)"
  /usr/bin/time -p $P src/tile_table.py --T $T --n 6 --out out/tiles6_T${tag}.jsonl
  echo "end $T $(date)"
done
