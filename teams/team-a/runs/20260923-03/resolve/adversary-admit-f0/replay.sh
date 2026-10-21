#!/bin/sh
# resolve/adversary-admit-f0 replay (run from this directory; ~10-15 min on 2 cores).
# Object: git show 8cff644:teams/team-a/runs/20260923-03/admission-audit/admit_indep.py
#         (already copied to object_8cff644/admit_indep.py; make_repaired.py checks its sha256).
set -e
PY=/opt/homebrew/bin/python3
$PY make_repaired.py                                   # expect object 004215ae..., RA1 579f9cdf..., R2 (see SHA256SUMS.txt)
$PY static_str_sites.py object_8cff644/admit_indep.py > static_str_sites_object.log   # 54 sites
$PY static_str_sites.py repaired/admit_indep_R2.py > static_str_sites_R2.log         # 54 sites
$PY digit_mechanism.py 1100 1075 1060                  # mechanism of R-A (digit counts of gap strings)
$PY run_resolution.py B C D E F A G H                   # expect "TOTAL FAIL: 0"
