#!/bin/bash
# DISCOVERY driver (not a proof): frozen-point cutting-plane loop using the exact
# verifier ../wp_verify.py as a complete placement oracle.
# usage: bash loop.sh LNUM START_STATE TAG MAXIT [MARGIN] [DELTA]
set -e
cd "$(dirname "$0")"
LN=$1; ST=$2; TAG=$3; MAXIT=$4; MARGIN=${5:-0.004}; DELTA=${6:-0.0005}
EXTRA=${7:-""}
for i in $(seq 1 $MAXIT); do
  OUT=runs/${TAG}_it$i.json
  node wpdisc.js --L $LN/256 --delta $DELTA --out $OUT --resume $ST ${EXTRA:+--extra $EXTRA} --freeze 1 --scan 0 --cells 0 --maxaddp 300 --hmin 0.003 --hmin0 0.003 --minutes 15 ${VOR:+--voracle $VOR} ${LPS:+--lp $LPS} > runs/log_${TAG}_it$i.txt 2>&1
  tail -1 runs/log_${TAG}_it$i.txt | head -c 300; echo
  grep ' obj=' runs/log_${TAG}_it$i.txt | tail -1 | head -c 120; echo
  python make_cert.py $OUT ../certs/cert_${TAG}_it$i.txt --L $LN/256 --K 14 --margin $MARGIN
  if python ../wp_verify.py ../certs/cert_${TAG}_it$i.txt --procs 6 --minw 1e-4 --maxfail 1000000 --failout ../certs/fail_${TAG}_it$i.json > ../certs/ver_${TAG}_it$i.txt; then
     echo "VERIFIED at iteration $i: ../certs/cert_${TAG}_it$i.txt"; tail -2 ../certs/ver_${TAG}_it$i.txt; exit 0
  fi
  tail -3 ../certs/ver_${TAG}_it$i.txt
  python fail2extra.py ../certs/fail_${TAG}_it$i.json runs/extra_${TAG}_it$i.json
  EXTRA=runs/extra_${TAG}_it$i.json
  ST=$OUT
done
echo "not verified after $MAXIT iterations"
