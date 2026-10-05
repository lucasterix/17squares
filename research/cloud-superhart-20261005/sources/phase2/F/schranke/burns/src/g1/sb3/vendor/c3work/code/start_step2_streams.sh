#!/bin/bash
# stream A starts when the BLTR_2323 exact pool is done, stream B when the BL_2333 run has ended
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
(
  until grep -q "EXACT" log_cd4_u12_BLTR_2323.txt; do sleep 60; done
  nice -n 3 ./tbnb_queue.sh 1 6:4 6:3 6:2 6:1 6:0 7:4 7:3 7:2 7:1 7:0
) &
(
  while kill -0 18693 2>/dev/null; do sleep 60; done
  nice -n 3 ./tbnb_queue.sh 1 9:4 9:3 9:2 9:1 9:0 11:2 11:1 11:0 10:0 8:0 11:3
) &
wait
