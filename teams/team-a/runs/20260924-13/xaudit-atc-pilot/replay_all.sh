#!/bin/zsh
# Replay of the xaudit-atc-pilot checks (auditor's own code only; one process at a time; about 7 CPU-minutes).
# Expected final line of each step in brackets.  Nothing here writes into ../atc-pilot/.
cd "$(dirname "$0")"
P=/opt/homebrew/bin/python3
SCR=${TMPDIR:-/tmp}
$P xa_boxcheck.py            | tail -1   # [XA BOXCHECK PASS]            ~1 s
$P xa_lemmas.py              | tail -1   # [XA LEMMAS PASS]              ~1 s
$P xa_mutations.py "$SCR"    | tail -1   # [XA MUTATIONS PASS]           ~3 s
$P xa_control.py             | tail -1   # [XA CONTROL PASS]             ~15 s
$P xa_e1.py                  | tail -1   # [XA E1 PASS]                  <1 s
$P xa_indep.py box 492689/1280000 497689/1280000 492689/1280000 497689/1280000 18 600 | tail -1  # [XA INDEP BOX EXCLUDED] ~15 s
$P xa_indep.py grid          | tail -1   # [XA INDEP GRID PASS]          ~100 s
$P xa_counter.py 200         | tail -1   # [XA COUNTER PASS]             ~120 s
$P xa_extreme.py 2 6 1/50    | tail -1   # [XA EXTREME PASS]             ~60 s
$P xa_disc78.py 140          | tail -2   # DISCOVERY only: largest separation margin found -0.121429   ~75 s
$P xa_probe_tip.py          | tail -3   # DISCOVERY only: per-leaf table of the kept tip   ~40 s
rm -rf __pycache__
