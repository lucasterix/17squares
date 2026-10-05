#!/bin/bash
# Stichprobenprofil (macOS sample) einer Baumrunde in der Iterationsphase (F/schranke, 05.10.2026); nur analysis/prof wird beschrieben.
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
source $M/ft_f10_c3r2/env.sh
cd $M/ft_f10_c3r2
export NODE_INIT_OUTDIR=$M/analysis/prof NODE_MAXIT=40 RR_REFRESH_IT=8
$PY tools/rulecg.py state/f10_c3_r.2.5.2.2.0_PR3.pkl PRSAMP --variant PR --npts 800 --nrules 800 --tbudget 3000 --rss_gb 6 > $M/analysis/prof/sample_round.log 2>&1 &
P=$!
# warten bis die Iterationen laufen (Zeile "it 0")
until grep -q " it 0 " $M/analysis/prof/sample_round.log 2>/dev/null || ! kill -0 $P 2>/dev/null; do sleep 5; done
sleep 30
sample $P 90 -file $M/analysis/prof/sample_iter.txt > /dev/null 2>&1
grep -E "^FIRST" $M/analysis/prof/sample_round.log | cut -c1-200 > $M/analysis/prof/sample_first.txt
kill $P 2>/dev/null
