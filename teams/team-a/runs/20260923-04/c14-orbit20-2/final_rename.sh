#!/bin/sh
# final_rename.sh -- regenerate every checked renaming of the (0101,0101) jobs from the final certificate files
set -e
for j in H1H1_pp H1H1_pp_ta H1H1_pm H1H1_pm_ta H1H1_pm_tb; do
  case $j in
    *pp*) SYMS="D H DH" ;;
    *pm*) SYMS="DS H HDS" ;;
  esac
  for s in $SYMS; do
    rm -f certs_derived/${j}__$s.jsonl.gz certs_derived/${j}__$s.header.json
    /opt/homebrew/bin/python3 o20_symm.py $s certs_tile/$j certs_derived/${j}__$s
  done
done
