#!/bin/bash
# DISCOVERY driver (not a proof): cover side with lattice-point generation (packdisc.js with h < 1/2)
# and the exact verifier ../wp_verify.py as complete placement oracle.
# usage: bash loop2.sh LNUM START_STATE TAG MAXIT MARGIN H NLAT MINUTES
set -e
cd "$(dirname "$0")"
LN=$1; ST=$2; TAG=$3; MAXIT=$4; MARGIN=${5:-0.0015}; H=${6:-0.4999}; NLAT=${7:-1024}; MIN=${8:-30}
EXTRA=${9:-""}
for i in $(seq 1 $MAXIT); do
  OUT=runs/${TAG}_it$i.json
  node packdisc.js --L $LN/256 --nlat $NLAT --h $H --resume $ST ${EXTRA:+--extra $EXTRA} --out $OUT --minutes $MIN --sep 4 --maxaddq 200 --maxaddp ${MAXADDP:-150} --maxrows 3000 --lp lp2 ${VOR:+--voracle $VOR} ${NOROWS:+--norows 1} > runs/log_${TAG}_it$i.txt 2>&1
  tail -2 runs/log_${TAG}_it$i.txt | cut -c1-250
  python make_cert.py $OUT ../certs/cert_${TAG}_it$i.txt --L $LN/256 --K 14 --margin $MARGIN
  if python ../wp_verify.py ../certs/cert_${TAG}_it$i.txt --procs 6 --minw 1e-4 --maxfail 1000000 --failout ../certs/fail_${TAG}_it$i.json > ../certs/ver_${TAG}_it$i.txt; then
     echo "VERIFIED at iteration $i: ../certs/cert_${TAG}_it$i.txt"; tail -2 ../certs/ver_${TAG}_it$i.txt; exit 0
  fi
  tail -3 ../certs/ver_${TAG}_it$i.txt
  [ -f ../certs/fail_${TAG}_it$i.json ] || { echo "no failure list (exact checks failed)"; exit 1; }
  python fail2extra.py ../certs/fail_${TAG}_it$i.json runs/extra_${TAG}_it$i.json
  EXTRA=runs/extra_${TAG}_it$i.json
  ST=$OUT
done
echo "not verified after $MAXIT iterations"
