#!/bin/sh
# DISCOVERY batch runner (floats).  usage: sh batch.sh <mode> <seed> <seconds_per_family> <hops> <family>...
# Run from the h16/discovery directory.  Writes ../campaign/<mode>_<family>_s<seed>.json
mode=$1; seed=$2; secs=$3; hops=$4; shift 4
export E1PATH=${E1PATH:-../../../../../../archive/legacy_workspace/candidate_data.json}
for fam in "$@"; do
  node h16search.js "$mode" "$fam" "$seed" 100000 "$hops" "$secs" "../campaign/${mode}_${fam}_s${seed}.json" 2> "../campaign/${mode}_${fam}_s${seed}.log"
done
