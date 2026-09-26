#!/bin/bash
# p2-s33 extra steps (restart attempt): input-tamper negative controls via env overrides, a2 Hessian file at 3/250.
set -u
cd "$(dirname "$0")"
A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
B=./rust/target/release/s33check
EXIT=logs/exit_codes_extra.txt
: > $EXIT
rc=0
step() { name=$1; exp=$2; shift 2; t0=$(date +%s); if [ "$1" = env ]; then nice -n 5 "$@" > logs/$name.log 2>&1; e=$?; else nice -n 5 $B "$@" > logs/$name.log 2>&1; e=$?; fi; t1=$(date +%s)
  ok=OK; if [ "$exp" = "x" ]; then ok=INFO; elif [ "$e" != "$exp" ]; then ok=UNEXPECTED; rc=1; fi
  echo "$name exit $e expected $exp $ok ($((t1-t0))s)" | tee -a $EXIT; }
echo "binary $(shasum -a 256 $B | cut -c1-16)" | tee -a $EXIT
step NEG_R01_missing_class13 1 replay neg_inputs/bootstrap_eps0_1_d1_100_MISSING_CLASS13.json --tag NEGMISSCL13_bootstrap_eps0_1_d1_100
step NEG_R01_delta_1_50       1 replay $A2/bootstrap_eps0_1_d1_100.json --delta 1/50 --rcap 1/50
echo "ALL_AS_EXPECTED=$([ $rc = 0 ] && echo yes || echo NO)" | tee -a $EXIT
exit $rc
