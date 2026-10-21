#!/bin/sh
# Replay of the audit xaudit-c14-orbit20 (own code only; run from this directory).
# Inputs are read-only files of ../c14-orbit20/ and archive/legacy_workspace/candidate_data.json;
# out/e1_rational_at_V.json = git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
P=/opt/homebrew/bin/python3
O=../c14-orbit20
$P xv_verify.py struct                                   > out/struct.log
$P xv_verify.py point $O/certs_point/*.json              > out/point.log
$P xv_verify.py tile $O/certs_tile/H1H1_pm $O/certs_tile/H1H1_pp > out/tile.log
mv H1H1_pm.boxes.json H1H1_pp.boxes.json out/
$P xv_cover.py out/H1H1_pp.boxes.json --sym              > out/cover.log
$P xv_cover.py out/H1H1_pm.boxes.json                   >> out/cover.log
$P xv_witness.py $O/witness_in $O/certs_point              > out/witness.log
$P xv_lost.py $O/witness_in 14                           > out/lost.log
$P xv_e1.py ../../../../../archive/legacy_workspace/candidate_data.json out/e1_rational_at_V.json > out/e1.log
$P xv_neg.py $O/certs_point/pt_0101_pp_aa.json $O/certs_point/pt_0101_pp_wl.json > out/neg.log
$P xv_lp.py --check out/lp_point_*.json                  > out/lp_check.log
tail -n 1 out/point.log out/tile.log out/witness.log out/lost.log out/e1.log out/neg.log
cat out/cover.log out/lp_check.log
