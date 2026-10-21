#!/bin/sh
# adversary-admit replay (Team A 20260923-03). Run from this directory:  sh replay.sh
# object_copy/admit_indep.py must equal `git show 8cff644:teams/team-a/runs/20260923-03/admission-audit/admit_indep.py`
# (checked by ref_pin_check.py, sha256 004215ae...). About 8 minutes on one core.
set -e
export PYTHONDONTWRITEBYTECODE=1
PY=/opt/homebrew/bin/python3
$PY ref_pin_check.py | tail -n 2                          # expect: ALL PASS
$PY attack_guards.py | tail -n 1                          # expect: guards: 72 cases, 1 findings (G50, see REPORT)
$PY make_mutations.py | tail -n 1                         # expect: mutations: 22 files x 2 modes, 0 disagreements
$PY check_author_controls.py | tail -n 1                  # expect: 37 geometric + 38 invalid, 0 disagreements
$PY attack_geometry.py 20260923 3000 300 | tail -n 3      # expect: 11984 decisions, 0 mismatches; 300+300 configs, 0 mismatches
$PY attack_sturm.py 20260923 400 | tail -n 1              # expect: STURM ATTACK: 0 findings
$PY bigdigits_check.py 1100 --bf                          # expect: object exit=2 INTERNAL_ERROR; repairA exit=0; bf feasible=True
echo "REPLAY DONE"
