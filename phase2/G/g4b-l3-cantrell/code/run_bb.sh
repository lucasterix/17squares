#!/bin/bash
# PRIMARY production run: Cantrell double arch, tau in [35,39]^2 (i<=j), slabs 1/4 deg, window 1/10 deg; then checker,
# negative controls and FLOAT validation
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code/s42c
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 G4B_W=1/10
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
/usr/bin/time -p $PY -u bb_arch.py ../../cert/arch_35_39.jsonl 35 39 1/4 > ../../runs/bb_arch.log 2> ../../runs/bb_arch.time
echo BB_DONE > ../../runs/bb.done
cd ../../checker
/usr/bin/time -p ./check_arch ../cert/arch_35_39.jsonl > ../runs/check_arch.log 2> ../runs/check_arch.err; echo "exit $?" >> ../runs/check_arch.log
cd ../code
/usr/bin/time -p $PY -u nc_arch.py > ../runs/nc_arch.log 2> ../runs/nc_arch.time
cd s42c
/usr/bin/time -p $PY -u validate_arch.py > ../../runs/validate_arch.log 2> ../../runs/validate_arch.time
echo ALL_DONE >> ../../runs/bb.done
