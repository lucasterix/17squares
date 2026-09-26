#!/bin/bash
# batch 4 (restart 2): live end-to-end estimator check, final revalidation table, test suite (sequential)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
echo "== livecheck $(date)"; /usr/bin/time -p $PY livecheck.py 3
echo "== revalidate $(date)"; /usr/bin/time -p $PY revalidate.py
echo "== tests $(date)"; /usr/bin/time -p $PY test_engine.py; echo "test_exit=$?"
echo "== tables $(date)"; $PY make_tables.py > /dev/null; echo "done $(date)"
