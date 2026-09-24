#!/bin/zsh
# Exact replay for consumer-design (Team A run 20260924-16).  Fractions only; about 15 CPU-s total.
# Expected final lines: INNER BOUNDS PASS / XR CHECK PASS / WITNESS CHECK PASS / TE CHECK PASS / TOP PROBE PASS
cd "$(dirname "$0")"
P=/opt/homebrew/bin/python3
$P inner_bounds.py | tail -1
$P xr_check.py 1500 20260924 | tail -1
$P witness_check.py | tail -1
$P te_check.py | tail -1
$P te_top_probe.py | tail -1
# DISCOVERY (floats, not evidence; ~1-10 min each): see REPORT section 5 for the recorded outputs in out/
# $P disc_pair_margin.py XR 7 8 200 2 ; $P disc_pair_margin.py XR 7 8 200 2 tt ; $P disc_pair_margin.py HMAX 7 8 200 2
# $P disc_pair_margin.py INN 7 8 200 2 ; $P disc_pair_margin.py XRI 7 8 200 2 ; $P disc_single_margin.py XR 8 100 1
