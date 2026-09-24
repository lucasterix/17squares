#!/bin/zsh
# Exact replay for consumer-design-v2 (Team A run 20260924-18).  Fractions only.  No bytecode is written.
# Expected final lines (about 45 CPU-s in total):
#   V2 CHECK PASS / S1J ANALYTIC PASS / S1J WIT CHECK PASS /
#   S1J witness depth<=7: REFUTED at level 7 token (0, 2) /
#   S1J nbhd1000 (delta=1/1000, tilts: whole I_7 x I_8) depth<=7: REFUTED at level 7 token (0, 2) /
#   S1J pstar16 depth<=7: REFUTED at level 7 token (2, 3)
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
P=/opt/homebrew/bin/python3
G=/Library/Developer/CommandLineTools/usr/bin/git
[ -f out/e1_rational_at_V.json ] || $G show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json > out/e1_rational_at_V.json
$P v2_check.py out/e1_rational_at_V.json | tail -1
$P s1j_analytic.py | tail -1
$P s1j_wit.py | tail -1
$P s1j_prop.py witness 7 | tail -1
$P s1j_prop.py nbhd1000 7 | tail -1
$P s1j_prop.py pstar16 7 | tail -1
# Longer controls (exact; recorded in out/): mutations and the si20 positive control
#   $P s1j_prop.py witness_noT0 7   -> NOT REFUTED (about 3 min)      out/s1j_witness_noT0.log
#   $P s1j_prop.py witness_noT1 7   -> NOT REFUTED (about 3 min)      out/s1j_witness_noT1.log
#   $P s1j_prop.py control_si20 6   -> 0 of 9 wrongly refuted (~8 min) out/s1j_control_si20.log
#   $P s1j_prop.py pstar18 6        -> NOT REFUTED (inconclusive)     out/s1j_pstar18.log
#   $P s1j_prop.py nbhd400 8        -> NOT REFUTED (inconclusive)     out/s1j_nbhd400.log
# DISCOVERY (floats, not evidence): disc_stage1_joint.py relax V 20 1 ; disc_s1j_box.py 7 8 12 1 ;
#   disc_s1j_box.py 7 8 40 2 xr   (outputs in out/disc_*.log)
