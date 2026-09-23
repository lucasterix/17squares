#!/bin/bash
# DISCOVERY: remaining subtrees of the w1 = 21/20 certificate (cover_search_v2.js, SUBPATH), run sequentially
P=a0,b1,c0,d0
run() { sp=$1; f=w1050_$(echo $sp | tr -d ,); if [ -s cert/sub/$f.out ]; then echo "$sp exists"; return; fi; SUBPATH=$sp node discovery/cover_search_v2.js 1050 1000 cert/sub/$f.json.gz 1150 > cert/sub/$f.out 2> cert/sub/$f.log; echo "$sp $(cat cert/sub/$f.out)"; }
for a in 0 1; do for b in 0 1; do for c in 0 1; do for d in 0 1; do
  s=a$a,b$b,c$c,d$d
  if [ "$s" = "a1,b1,c1,d0" ]; then continue; fi
  run $P,$s
done; done; done; done
Q=$P,a1,b1,c1,d0
for a in 0 1; do for b in 0 1; do for c in 0 1; do for d in 0 1; do
  s=a$a,b$b,c$c,d$d
  if [ "$s" = "a1,b1,c1,d1" ]; then continue; fi
  run $Q,$s
done; done; done; done
echo CHAIN A DONE
