#!/bin/zsh
# after cert5.sh: negative controls, re-targeted controls, profile, k=4 corollary, E1 control for fourtilt_5deg_V
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
C=certs/fourtilt_5deg_V.json; D=certs/controls_5deg; mkdir -p $D
./run.sh 1200 src/controls_cert2.py $C $D; echo "controls exit $?"
for TT in 5 4.7072; do
  ./run.sh 600 src/make_cert.py --T $TT --alpha 5.0 --alpha_rad 8727/100000 --mode A --ns 14 --wi out/fp11_pass8.npz --ext out/cg11_a5_ext.json --no_declared --out $D/retarget_T$TT.json
  ./run.sh 600 src/verify_class_a.py $D/retarget_T$TT.json --only 0,1,215,1495 --out $D/retarget_T$TT.pathA.jsonl > $D/retarget_T$TT.verA.txt 2>&1
  ./run.sh 900 src/s8copy/pathb.py --cert $D/retarget_T$TT.json --only 0,1,215,1495 --out $D/retarget_T$TT.pathb.jsonl > /dev/null 2>&1
  $PY src/retarget_check.py $D/retarget_T$TT.json $D/retarget_T$TT.pathA.jsonl $D/retarget_T$TT.pathb.jsonl 14 > $D/retarget_T$TT.check.json; echo "retarget T=$TT check exit $?"; cut -c1-300 $D/retarget_T$TT.check.json
done
$PY src/make_profile.py $C out/verA_fourtilt_5deg_V.jsonl certs/fourtilt5_profile.json out/verB_fourtilt_5deg_V.jsonl; echo "profile exit $?"
$PY src/cor_k4_check.py $C 216 out/verB_fourtilt_5deg_V.jsonl; echo "cor_k4 exit $?"
./run.sh 600 src/e1_control.py --T 11689/2500 --w out/fp11_pass8.npz --ext out/cg11_a5_ext.json 2>&1 | tail -3
echo "== post5 done"
