#!/bin/sh
# certified tiling of the (H1,H1) pair jobs of the strengthened relaxation (wl + diagonal aa pairs)
cd c14x
job=$1; signs=$2; extra=$3
C14X_STRONG=wl,aa C14X_AA_PAIRS=01:10,01:12,02:13,03:12,10:21,12:21,12:23,20:31,21:30,21:32,23:32 /opt/homebrew/bin/python3 o20_tile.py $job 20 0101,0101 $signs --init 4 --depth 10 --maxnodes 40000 --secs 1150 --boxsecs 150 $extra
