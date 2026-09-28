#!/bin/bash
# Local runner for tied B&B families (f,c): tbnb_queue_local.sh NPAR f:c [f:c ...]
# Requires KLEDDAMAG_SRC (Kleddamag 57519bb, certificate.json SHA-256 280af3d4...).
# Results for the cloud: tbnb_f<f>_c<c>/{root.json,events.jsonl,lib/*.npy} (rows/ is not needed).
set -u
cd "$(dirname "$0")"
: "${KLEDDAMAG_SRC:?KLEDDAMAG_SRC must be set}"
export LP_SOLVER=simplex CHECK_SAFETY=1e-5
NPAR=$1; shift
for fc in "$@"; do
  f=${fc%:*}; c=${fc#*:}; d=tbnb_f${f}_c${c}
  [ -f $d/root.json ] || python3 make_tied_roots.py $f $c $d
  echo "$(date +%H:%M) START $d" >> log_tbnb_queue_local.txt
  python3 -u tbnb.py $d $NPAR >> log_$d.txt 2>&1
  echo "$(date +%H:%M) END $d $(tail -1 log_$d.txt)" >> log_tbnb_queue_local.txt
done
