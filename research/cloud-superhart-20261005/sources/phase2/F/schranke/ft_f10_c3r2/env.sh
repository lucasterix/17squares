# Teilungsbaum mit Bibliotheksimport auf s17 (F/schranke, 04.10.2026, 21:30; Übernahme): wie ft_f9_c3 (gewöhnliche Teilungen,
# Regel-Blätter, exakt prüfbar), Wurzel = letzter Kettenzustand, ohne CPU-Grenze.  KEIN SHADOW_LIB.
export S=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/ft_f10_c3r2
export PY=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3
export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src
export LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
export PYTHONPYCACHEPREFIX=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/pycache NUMBA_CACHE_DIR=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/numba_cache
export TB_WIDTHS=1/1500 THM_LIBS=0
export EARLY_OPEN=0.02 EARLY_OPEN_IT=10 BF_MINGAP=0.012
export NODE_POOL=1 RR_POOL=1 PURGE_MIN=3000
export ROUND_FLAT=1e-3 ROUND_FLAT_IT=5 ROUND_FLAT_MARGIN=0.002 CHECK_BELOW=0.0005
unset SHADOW_LIB
export RR_IMPORT=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/tmp/lib/all_active.pkl
export PR_NPTS_KEEP=3000 PR_NRULES_KEEP=2000
export SPLIT_PROBE=1 SPLIT_PROBE_MIN=0.002 SPLIT_PROBE_NCUT=1 SPLIT_PROBE_TLIM=1200
export RR_COMPACT=1 RR_POOL_SHRINK=1 RR_REFRESH_IT=8
export EARLY_MARGIN=0.003 EARLY_MARGIN_IT=10
export PURGE_SLACK=1e-4 PURGE_AGE=6 RR_ROW_SLACK=0.05 RR_POOL_PASSES=1 RR_COMPACT_RC=0.05 RR_REFRESH_MAXADD=3000 RR_DROP_RC=0.05 RR_COMPACT_MAX=3000 RR_LP_MAXCOLS=3000
export TREE_ROUND_TBUDGET=40000
# 04.10. 23:50: Stillstand schon bei zwei Runden < 0,006 (Probe r.2.4.3: Bandteilung schließt Kinder sofort, Runden bringen 0,005)
export STALL_GAIN=0.006
