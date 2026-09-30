#!/bin/bash
# Local runner for tied B&B families (f,c): tbnb_queue_local.sh NPAR f:c [f:c ...]
# Requires KLEDDAMAG_SRC (Kleddamag 57519bb, certificate.json SHA-256 280af3d4...).
# Results for the cloud: tbnb_f<f>_c<c>/{root.json,events.jsonl,lib/*.npy,lib/*.cg.json} (rows/ is not needed).
# Column generation (tbnb_cg.py) is off unless CG_ROUNDS > 0 is exported by the caller (CG_POINTS, CG_GAP, CG_TBUDGET).
set -u
cd "$(dirname "$0")"
: "${KLEDDAMAG_SRC:?KLEDDAMAG_SRC must be set}"
export LP_SOLVER=simplex CHECK_SAFETY=1e-5
NPAR=$1; shift
for fc in "$@"; do
  f=${fc%:*}; c=${fc#*:}; d=tbnb_f${f}_c${c}
  [ -f $d/root.json ] || python3 make_tied_roots.py $f $c $d
  echo "$(date +%H:%M) START $d" >> log_tbnb_queue_local.txt
  # optionale Einstellungen je Familie (z. B. CG_GAP, M9): in einer Subshell, damit sie nicht in die nächste Familie wirken
  ( [ -f $d/env.sh ] && . $d/env.sh; exec python3 -u tbnb.py $d $NPAR ) >> log_$d.txt 2>&1; rc=$?
  last=$(tail -1 log_$d.txt)
  # END only for a finished tree (the push watchers count ' END '); a crash or kill is logged as ABORT
  if [ $rc -eq 0 ] && [[ "$last" == STOP*" open 0" ]]; then tag=END; else tag="ABORT(rc=$rc)"; fi
  echo "$(date +%H:%M) $tag $d $last" >> log_tbnb_queue_local.txt
done
