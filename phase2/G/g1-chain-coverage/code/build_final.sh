#!/bin/zsh
# final build: analysis -> numbers -> tables -> tex -> cpu -> answer + RESULT.md -> manifest
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage
cd $D
$PY code/analyze2.py > logs/analyze2_final.log 2>&1 || { echo analyze2 failed; tail -5 logs/analyze2_final.log; exit 1; }
$PY code/write_result.py > logs/write_result.log 2>&1 || { echo write_result failed; tail -5 logs/write_result.log; exit 1; }
$PY code/make_tables.py > logs/make_tables.log 2>&1 || { echo make_tables failed; tail -5 logs/make_tables.log; exit 1; }
(cd tex && tectonic -X compile chain_coverage.tex --outdir . > compile.log 2>&1 && tectonic -X compile chain_coverage_filled.tex --outdir . > compile_filled.log 2>&1) || { echo tex failed; exit 1; }
G1_FINAL_EST=${1:-900} $PY code/cpu_total.py
date '+%H:%M' > runs/end_time.txt
$PY code/final_text.py > logs/final_text.log 2>&1 || { echo final_text failed; tail -5 logs/final_text.log; exit 1; }
$PY code/make_manifest.py
echo "build ok $(date)"
