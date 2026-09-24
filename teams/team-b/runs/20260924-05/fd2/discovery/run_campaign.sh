#!/usr/bin/env bash
# DISCOVERY campaign driver (fd2).  Deterministic: fixed family list, fixed start counts, seeds derived from
# (campaign id, family, start index) inside fd_search.js, counted L-BFGS budgets (defaults of fd_search.js:
# ITCAP=250000, HOPS=10, MAXIT=3000, MAXSTEPS=80, SHAKES=2).  One process per campaign.
# usage (from this directory): bash run_campaign.sh <campaign_id> <m> <w> [family ...]
set -u
CID=$1; M=$2; W=$3; shift 3
FAMS=${*:-"pack16 wA wB wC grid cross diag e1v random"}
OUTD=../campaign
mkdir -p $OUTD
for fam in $FAMS; do
  case $fam in
    pack16) N=40 ;; grid|random) N=48 ;; *) N=32 ;;
  esac
  node fd_search.js "$CID" "$M" "$W" "$fam" 0 "$N" "$OUTD/${CID}_${fam}.jsonl" 2>> "$OUTD/${CID}.log"
done
echo "campaign $CID done" >> "$OUTD/${CID}.log"
