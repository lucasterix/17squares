#!/bin/sh
# usage: sh tools/run_exact_batch_v1.sh exact/batch_P.txt OUT.jsonl  (lines: OUTDIR FILE); sequential, one python at a time
while read -r outdir f; do [ -n "$f" ] && python tools/exact_admit_v1.py "$outdir" "$f"; done < "$1" >> "$2"
