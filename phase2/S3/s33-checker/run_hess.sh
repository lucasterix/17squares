#!/bin/bash
# own Hessian box bounds at the certificate radii, compared with a2's files
cd "$(dirname "$0")"
A2=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius
B=./rust/target/release/s33check
for r in "1 100" "1 125" "1 200" "7 1000" "17 1000"; do
  set -- $r
  S=""
  [ -f $A2/hess_signed_$1_$2.json ] && S=$A2/hess_signed_$1_$2.json
  $B hess $1 $2 $A2/hess_bounds_$1_$2.json $S > logs/hess_$1_$2.log 2>&1
  echo "hess_$1_$2 exit $?"
  grep -v "^ok" logs/hess_$1_$2.log | tail -4
done
