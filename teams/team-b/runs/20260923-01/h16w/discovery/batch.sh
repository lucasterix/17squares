#!/bin/bash
# DISCOVERY ONLY. Float falsifier campaign for H16W (3 processes, ~18 min each).
# usage (from the h16w directory): bash discovery/batch.sh <proc> ; logs in campaign/
P=$1
S=270
run() { W1=$1 node discovery/h16w_search.js $2 $3 1000 15 $S campaign/$4.json 2> campaign/$4.log; }
if [ "$P" = "A" ]; then
  run 1.0958 wA 11 w10958_wA_s11; run 1.0958 wAz2 12 w10958_wAz2_s12; run 1.0958 gridm1 13 w10958_gridm1_s13; run 1.0958 random 14 w10958_random_s14
elif [ "$P" = "B" ]; then
  run 1.0958 wB 21 w10958_wB_s21; run 1.0958 wBz2 22 w10958_wBz2_s22; run 1.0958 cross 23 w10958_cross_s23; run 1.0958 gridm1 24 w10958_gridm1_s24
else
  run 1.029 wA 31 w1029_wA_s31; run 1.029 wB 32 w1029_wB_s32; run 1.029 gridm1 33 w1029_gridm1_s33; run 1.029 cross 34 w1029_cross_s34
fi
