#!/bin/sh
# final_pipeline.sh -- c14-orbit20-2: derive all checked renamings of the (0101,0101) jobs, verify every
# certificate from scratch with o20_verify.py (via verify_jobs.py), compute the union coverage and the closure.
# Run from this directory after the tiling jobs have stopped.  Idempotent: verify_jobs.py skips unchanged files.
set -e
PY=/opt/homebrew/bin/python3
mkdir -p certs_derived
for j in H1H1_pp H1H1_pp_ta H1H1_pm H1H1_pm_ta H1H1_pm_tb; do
  [ -f certs_tile/$j.jsonl.gz ] || continue
  case $j in
    *pp*) SYMS="D H DH" ;;          # D: pp -> mm ; H: (0202,0202) pp ; DH: (0202,0202) mm
    *pm*) SYMS="DS H HDS" ;;        # DS: swapped boxes of (+,-) ; H and HDS: (0202,0202) (+,-)
  esac
  for s in $SYMS; do
    rm -f certs_derived/${j}__$s.jsonl.gz certs_derived/${j}__$s.header.json
    $PY o20_symm.py $s certs_tile/$j certs_derived/${j}__$s
  done
done
$PY verify_jobs.py out/verify_main.json certs_tile/S_0102_p certs_tile/S_010B_p certs_tile/S_010B_m certs_tile/S_0B0B_p \
    $(ls certs_tile/H1H1_*.jsonl.gz | sed 's/.jsonl.gz//')
$PY verify_jobs.py out/verify_derived.json $(ls certs_derived/*.jsonl.gz | sed 's/.jsonl.gz//')
$PY cover_union.py out/cover_union.json out/verify_main.json out/verify_derived.json
$PY closure20.py --json out/closure.json out/cover_union.json
