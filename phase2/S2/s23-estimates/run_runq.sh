#!/bin/zsh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
export NUMBA_CACHE_DIR=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s23-estimates/.numba_cache
export PYTHONDONTWRITEBYTECODE=1
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s23-estimates/code
exec /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python runq.py
