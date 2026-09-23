#!/bin/sh
# driver for the float discovery search (HEURISTIC); two sequential streams, run from this directory
P=/opt/homebrew/bin/python3
stream=$1
if [ "$stream" = "A" ]; then
  SEARCH_FORCE="0.8952,45;0.8952,45" $P search.py witness 40 1001 runs/A_witness_free.jsonl
  SEARCH_FORCE="0.8952,45;0.8952,45" $P search.py grid 40 1002 runs/A_grid_free.jsonl
  SEARCH_FORCE="0.8952,45;0.8952,45" $P search.py diag 40 1003 runs/A_diag_free.jsonl
  SEARCH_FORCE="30,45;0.8952,45" $P search.py witness 30 1004 runs/A_witness_t01ge30.jsonl
else
  SEARCH_FORCE="0.8952,45;8.03,45" $P search.py witness 30 2001 runs/B_witness_t3ge8.jsonl
  SEARCH_FORCE="0.8952,45;8.03,45" $P search.py grid 30 2002 runs/B_grid_t3ge8.jsonl
  SEARCH_FORCE="0.8952,45;20,45" $P search.py grid 30 2003 runs/B_grid_t3ge20.jsonl
  SEARCH_FORCE="0.8952,45;0.8952,45" $P search.py random 40 2004 runs/B_random_free.jsonl
fi
