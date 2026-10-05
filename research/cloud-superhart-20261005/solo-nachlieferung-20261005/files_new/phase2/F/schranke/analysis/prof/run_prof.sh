#!/bin/bash
# Profil einer Baumrunde (F/schranke, 05.10.2026): rulecg auf einem f10_c3-Knotenzustand unter cProfile, begrenzt auf wenige
# Iterationen; Ausgabe nur in analysis/prof (NODE_INIT_OUTDIR), Baumzustände bleiben unberührt.
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
source $M/ft_f10_c3r2/env.sh
cd $M/ft_f10_c3r2
export NODE_INIT_OUTDIR=$M/analysis/prof NODE_MAXIT=12 RR_REFRESH_IT=8
$PY -m cProfile -o $M/analysis/prof/round.prof tools/rulecg.py state/f10_c3_r.2.5.2.2.0_PR3.pkl PRPROF --variant PR --npts 800 --nrules 800 --tbudget 3000 --rss_gb 6 > $M/analysis/prof/round.log 2>&1
$PY -c "
import pstats
p = pstats.Stats('$M/analysis/prof/round.prof'); p.sort_stats('cumulative').print_stats(35)
" > $M/analysis/prof/round_stats.txt 2>&1
