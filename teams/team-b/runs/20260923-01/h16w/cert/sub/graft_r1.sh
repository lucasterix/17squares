#!/bin/bash
# DISCOVERY: generate subtrees for the residual cells of cert/partial_w1050.json.gz (round 1)
# usage: bash cert/sub/graft_r1.sh <parity 1|0>
par=$1; i=0
while read sp; do
  i=$((i+1)); if [ $((i % 2)) -ne $par ]; then continue; fi
  f=cert/sub/w1050_r1_$i
  SUBPATH=$sp node discovery/cover_search_v2.js 1050 1000 $f.json.gz 400 > $f.out 2> $f.log
  echo "$i $(cat $f.out)"
done < cert/sub/fpaths_w1050_r1.txt
echo "GRAFT CHAIN $par DONE"
