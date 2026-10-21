#!/bin/sh
# resume a tiling job in rounds of 1150 s until a round finishes without timeout (complete run) or MAX rounds
job=$1; signs=$2; extra=$3; max=$4
i=0
while [ $i -lt $max ]; do
  i=$((i+1))
  ./run_tile.sh $job $signs "$extra" > out/tile_${job}_loop_$i.log 2>&1
  if grep -q "PASS-COMPLETE-RUN" out/tile_${job}_loop_$i.log; then echo "$job complete run after round $i"; break; fi
done
