#!/bin/zsh
# Exact replay of the atc-pilot deliverables (one process at a time; about 1.5 CPU-minutes in total).
# Expected final lines are given in REPORT.txt.  The pilot lane itself (atcbox_pilot.py) is NOT re-run here:
# it stopped at box (7,8); make_cert.py regenerates the certificate of the one refuted box deterministically.
cd "$(dirname "$0")"
P=/opt/homebrew/bin/python3
shasum -a 256 -c out/PRE_RUN_SHA256.txt
$P make_cert.py              # box (7,7): REFUTED in 8 rounds; kept 2088, refuted leaves 2668; content sha256 f14abee5...
$P atcbox_check.py | tail -4 # ... ATCBOX CHECK PASS
$P atcbox_mutations.py | tail -1   # ATCBOX MUTATIONS PASS
$P atcbox_sample.py 400 | tail -1  # ATCBOX SAMPLE PASS
$P atcbox_control.py | tail -1     # ATCBOX CONTROL PASS
$P feas_search.py 7 8 5 580 | tail -1   # points: 25 excluded, 0 not excluded; feasible point: None
rm -rf __pycache__
