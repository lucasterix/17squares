#!/bin/bash
# p2-s33-checker: full pipeline of the foreign Rust checker. Every step's exit code is compared with the expected
# one (0 = must be accepted, 1 = must be rejected); the script exits 0 iff every step behaves as required.
# One process at a time (sequential), threads irrelevant (single-threaded Rust).
set -u
cd "$(dirname "$0")"
export CARGO_HOME="$PWD/cargo_home"
A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
B=./rust/target/release/s33check
EXIT=logs/exit_codes.txt
: > $EXIT
rc=0
step() {  # step <name> <expected exit> <args...>
  name=$1; exp=$2; shift 2
  t0=$(date +%s)
  if [ "$1" = env ]; then nice -n 5 "$@" > logs/$name.log 2>&1; e=$?; else nice -n 5 $B "$@" > logs/$name.log 2>&1; e=$?; fi
  t1=$(date +%s)
  ok=OK
  if [ "$exp" = "x" ]; then ok=INFO; elif [ "$e" != "$exp" ]; then ok=UNEXPECTED; rc=1; fi
  echo "$name exit $e expected $exp $ok ($((t1-t0))s)" | tee -a $EXIT
}
(cd rust && cargo build --release --offline > ../logs/build.log 2>&1) || { echo "build failed"; exit 1; }
echo "build ok $(shasum -a 256 $B | cut -c1-16)" | tee -a $EXIT

# ---- self tests: E1, own rows vs a1b, classes, arithmetic, enclosure soundness
step selftest 0 selftest
# ---- own Hessian box bounds, compared with a2's files (a2 bound >= own rigorous upper bound; none refuted)
for r in "1 100" "1 125" "1 200" "7 1000" "3 250" "17 1000"; do
  set -- $r
  S=""; [ -f $A2/hess_signed_$1_$2.json ] && S=$A2/hess_signed_$1_$2.json
  step hess_$1_$2 0 hess $1 $2 $A2/hess_bounds_$1_$2.json $S
done
# ---- tampered Hessian bound must be refuted (a2 file with one entry x 9/10 resp. x 99/100)
step hessval_1_100 0 hessval 1 100 $A2/hess_bounds_1_100.json
step NEG_hessval_tamper90 1 hessval 1 100 $A2/hess_bounds_1_100.json --tamper pair:8:1:7:3 7:t 7:t 9 10
step NEG_hessval_tamper999 1 hessval 1 100 $A2/hess_bounds_1_100.json --tamper shelfmid:6 6:t 6:t 999 1000
# ---- rule-5 configurations (genuine chart points, relaxed-chart points at side < U, E1 at U - 1e-9)
step configs 0 configs $A2/genuine_configs.json

# ---- positive replays: the ten certificates of Theorem 10.8 (rows 1-10)
step R01_fixed_d100      0 replay $A2/bootstrap_eps0_1_d1_100.json
step R02_fixed_d125      0 replay $A2/bootstrap_eps0_1_d1_125.json
step R03_c2_d200         0 replay $A2/bootstrap_eps6741_1000000_d1_200.json
step R04_c2_d7           0 replay $A2/bootstrap_eps6741_1000000_d7_1000.json
step R05_006_d125        0 replay $A2/bootstrap_eps6_1000_d1_125.json
step R06_00337_d100      0 replay $A2/bootstrap_eps337_100000_d1_100.json
step R07_0055_d125_h101  0 replay $A2/bootstrap_eps55_10000_d1_125_hinf101_100.json --hinf 101/100
step R08_003_d100_h101   0 replay $A2/bootstrap_eps3_1000_d1_100_hinf101_100.json --hinf 101/100
step R09_2s_c2_d125      0 replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json
step R10_2s_006_d100     0 replay $A2/bootstrap_2s_eps6_1000_d1_100.json

# ---- negative controls (must be rejected)
step NEG_R01_hess_x3        1 replay $A2/bootstrap_eps0_1_d1_100.json --hinf 3/1
step NEG_R01_drop_S4        1 replay $A2/bootstrap_eps0_1_d1_100.json --drop strut:8:3:16:1
step NEG_R01_drop_S13       1 replay $A2/bootstrap_eps0_1_d1_100.json --drop strut:3:3:12:1
step NEG_R01_drop_shelf     1 replay $A2/bootstrap_eps0_1_d1_100.json --drop shelfmid:6
step NEG_R01_vertexshelf    1 replay $A2/bootstrap_eps0_1_d1_100.json --replace shelfmid:6=shelf:6:2
step NEG_R01_rowlist        1 replay $A2/bootstrap_eps0_1_d1_100.json --tamper-rowlist
step NEG_R01_neglam         1 replay $A2/bootstrap_eps0_1_d1_100.json --tamper-lam
step NEG_R01_delta17        1 replay $A2/bootstrap_eps0_1_d1_100.json --delta 17/1000 --rcap 17/1000
step NEG_R01_eps0136        1 replay $A2/bootstrap_eps0_1_d1_100.json --eps 136/10000
step NEG_R04_delta100       1 replay $A2/bootstrap_eps6741_1000000_d7_1000.json --delta 1/100 --rcap 1/100
step NEG_R09_drop_S4        1 replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --drop strut:8:3:16:1
step NEG_R09_eps0137        1 replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --eps 137/10000
step NEG_R09_eps_G2         1 replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --eps 13708/1000000
step NEG_R10_drop_shelf     1 replay $A2/bootstrap_2s_eps6_1000_d1_100.json --drop shelfmid:6

# ---- input-tamper negative controls (attempt 2): tampered a1b gradient coefficient, tampered E1 coordinate
step NEG_selftest_rows_tamper 1 env S33_ROWS_EXACT=neg_inputs/rows_exact_TAMPER_grad.json $B selftest
step NEG_selftest_e1_tamper   1 env S33_E1_PATH=neg_inputs/e1_exact_TAMPER_x7.json $B selftest
step NEG_R01_e1_tamper        1 env S33_E1_PATH=neg_inputs/e1_exact_TAMPER_x7.json $B replay $A2/bootstrap_eps0_1_d1_100.json --tag NEGE1TAMPER_bootstrap_eps0_1_d1_100
step NEG_R01_missing_class13 1 replay neg_inputs/bootstrap_eps0_1_d1_100_MISSING_CLASS13.json --tag NEGMISSCL13_bootstrap_eps0_1_d1_100
step NEG_R01_delta_1_50       1 replay $A2/bootstrap_eps0_1_d1_100.json --delta 1/50 --rcap 1/50
# ---- robustness / information (not claims; exit codes recorded, they do not affect the verdict)
step INFO_R09_widen1pct     x replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --widen 1/100
step INFO_R10_widen1pct     x replay $A2/bootstrap_2s_eps6_1000_d1_100.json --widen 1/100
step INFO_R01_hess_x11      x replay $A2/bootstrap_eps0_1_d1_100.json --hinf 11/10
step INFO_R01_hess_x12      x replay $A2/bootstrap_eps0_1_d1_100.json --hinf 6/5
step INFO_R07_hinf102       x replay $A2/bootstrap_eps55_10000_d1_125_hinf101_100.json --hinf 102/100
step INFO_R08_hinf102       x replay $A2/bootstrap_eps3_1000_d1_100_hinf101_100.json --hinf 102/100
step INFO_R05_hinf101       x replay $A2/bootstrap_eps6_1000_d1_125.json --hinf 101/100
step INFO_R06_hinf101       x replay $A2/bootstrap_eps337_100000_d1_100.json --hinf 101/100
for X in 101/10000 105/10000 11/1000 12/1000; do
  step INFO_R01_delta_${X/\//_} x replay $A2/bootstrap_eps0_1_d1_100.json --delta $X --rcap $X
done
step INFO_R09_at_d100       x replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --delta 1/100 --rcap 1/100
step INFO_R09_at_d100_widen x replay $A2/bootstrap_2s_eps6741_1000000_d1_125.json --delta 1/100 --rcap 1/100 --widen 1/100
echo "ALL_AS_EXPECTED=$([ $rc = 0 ] && echo yes || echo NO)" | tee -a $EXIT
exit $rc
