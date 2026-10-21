#!/bin/zsh
# Replay for consumer-design-v2-check (NON-AUTHOR check; Team A run 20260924-18).  Fractions only; no bytecode.
# Expected final lines (about 10 CPU-s):
#   K CHECK PASS
#   K MUT PASS
#   K PROP inner78 subset=[(0, 2), (0, 3), (1, 3)] depth<=8: REFUTED at level 7 token (0, 2) ...
#   K PROP pstar16 subset=[(1, 3), (2, 2), (2, 3)] depth<=12: REFUTED at level 7 token (2, 3) ...
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
P=/opt/homebrew/bin/python3
G=/Library/Developer/CommandLineTools/usr/bin/git
[ -f out/e1_rational_at_V.json ] || $G show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json > out/e1_rational_at_V.json
$P k_check.py | tail -1
$P k_mut.py | tail -1
$P k_prop.py inner78 8 | tail -1
$P k_prop.py pstar16 12 | tail -1
# DISCOVERY (floats, not evidence): $P disc_mut.py noT0 1 ; $P disc_mut.py noT1 1 ; $P disc_mut.py both 1
