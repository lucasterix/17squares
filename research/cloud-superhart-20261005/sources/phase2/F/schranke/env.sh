# Umgebung für alle Läufe in F/schranke (source env.sh)
export S=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
export PY=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3
export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src
export LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
export PYTHONPYCACHEPREFIX=$S/pycache NUMBA_CACHE_DIR=$S/numba_cache
export TB_WIDTHS=1/1500 THM_LIBS=0
