#!/bin/sh
# Auditor's full replay (xaudit-c14-orbit20-2).  Run from this directory:  sh run_all.sh
# Uses only the auditor's code (xk_*.py) and the standard library; reads the producer's certificates read-only.
set -e
PY=/opt/homebrew/bin/python3
P=../c14-orbit20-2
$PY xk_verify.py --point $P/certs_point/pt_0101-0102_mm_m2-5_ta.json      # XK POINT PASS
sh run_replay.sh                                                           # all 4854 records, 2 processes (~25-35 min)
$PY xk_cover.py out/xk_cover.json out/xk_replay_A.json out/xk_replay_B.json  # 20 types CLOSED, 0 open of 1140
$PY xk_symm.py                                                             # XK SYMM PASS (25 images)
$PY xk_points.py $P/out/exact_0101-0202_pp_m1-128.json $P/out/exact_x0102mm_wlaa.json   # XK POINTS PASS
$PY xk_e1.py                                                               # XK E1 CONTROL PASS
$PY xk_neg.py                                                              # XK NEG PASS (14)
$PY xk_rowtest.py 3000                                                     # XK ROWTEST PASS
$PY xk_rowtest.py 1500 ends                                                # XK ROWTEST PASS (domain ends)
$PY xk_witness.py                                                          # XK WITNESS PASS (8 const-0 witnesses)
$PY xk_cover_tests.py                                                      # XK COVER TESTS PASS (non-vacuity of the cover test)
$PY xk_margin_note.py                                                      # 3.7827e-06 vs 3.7801e-06 (sqrt2 enclosures)
