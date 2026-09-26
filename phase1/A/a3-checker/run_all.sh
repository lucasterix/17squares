#!/bin/bash
# a3-independent-checker: full exact pipeline (Node.js, BigInt). Two queues (<= 2 heavy processes). Exit codes in
# logs/final/exit_codes.txt. FLOAT break searches are separate (run_break*.sh, chain4.sh; outputs in out/break_*).
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker
N=/opt/homebrew/bin/node; A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
mkdir -p logs/final out; : > logs/final/exit_codes.txt
run() { local name=$1; shift; nice -n 5 "$@" > logs/final/$name.log 2>&1; echo "$name $?" >> logs/final/exit_codes.txt; }
qA() {
  run e1check $N e1check.mjs
  run certcheck $N certcheck.mjs
  run extracheck $N extracheck.mjs
  run secondorder $N secondorder.mjs
  run hessbound $N hessbound.mjs
  run facecheck $N --max-old-space-size=8000 facecheck.mjs
  run genuinecheck $N genuinecheck.mjs
  run rp_eps0_d100 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json
  run rp_eps0_d125 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_125.json
  run rp_c2_d200 $N bootreplay.mjs $A2/bootstrap_eps6741_1000000_d1_200.json
  run rp_c2_d7 $N bootreplay.mjs $A2/bootstrap_eps6741_1000000_d7_1000.json
  run rp_006_d125 $N bootreplay.mjs $A2/bootstrap_eps6_1000_d1_125.json
  run rp_00337_d100 $N bootreplay.mjs $A2/bootstrap_eps337_100000_d1_100.json
  run rp_0055_d125_h101 $N bootreplay.mjs $A2/bootstrap_eps55_10000_d1_125_hinf101_100.json --hinf 101/100
  run rp_003_d100_h101 $N bootreplay.mjs $A2/bootstrap_eps3_1000_d1_100_hinf101_100.json --hinf 101/100
  run rp2s_c2_d125 $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json
  run rp2s_006_d100 $N bootreplay.mjs $A2/bootstrap_2s_eps6_1000_d1_100.json
  run rp2s_c2_d125_widen $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json --widen 1/100
  run rp2s_006_d100_widen $N bootreplay.mjs $A2/bootstrap_2s_eps6_1000_d1_100.json --widen 1/100
  run rp2s_c2_AT_d100 $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json --delta 1/100 --rcap 1/100
  run rp2s_c2_AT_d100_widen $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json --delta 1/100 --rcap 1/100 --widen 1/100
  # negative controls: these MUST exit 1
  run NEG_rp_eps0_dropS4 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json --drop-row strut:8:3:16:1
  run NEG_rp_eps0_dropS13 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json --drop-row strut:3:3:12:1
  run NEG_rp_eps0_dropshelf $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json --drop-row shelfmid:6
  run NEG_rp_eps0_delta17 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json --delta 17/1000 --rcap 17/1000
  run NEG_rp_eps0_hess_x3 $N bootreplay.mjs $A2/bootstrap_eps0_1_d1_100.json --hinf 3/1
  run NEG_rp2s_dropS4 $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json --drop-row strut:8:3:16:1
  run NEG_rp2s_false_eps0137 $N bootreplay.mjs $A2/bootstrap_2s_eps6741_1000000_d1_125.json --eps 137/10000
}
qB() {
  # extract a4b's npz certificates (read-only source) into a4b_npz/ (derived data, excluded from MANIFEST)
  A4B=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact
  for r in rho0.005_L4 rho0.008_L4 rho0.01_L5; do mkdir -p a4b_npz/$r; unzip -o -q $A4B/cert_bb_$r.npz -d a4b_npz/$r/bb; unzip -o -q $A4B/cert_slot_$r.npz -d a4b_npz/$r/slot; done
  mkdir -p a4b_npz/TAMPERSLOT; unzip -o -q $A4B/cert_slot_rho0.005_L4_TAMPERSLOT.npz -d a4b_npz/TAMPERSLOT/slot
  for t in rho0.005_L4 rho0.008_L4 rho0.01_L5; do run slot_$t $N --max-old-space-size=8000 slotcheck.mjs $t 100000000000 100000000000 11; done
}
qA & qB & wait
echo "ALLDONE" >> logs/final/exit_codes.txt
