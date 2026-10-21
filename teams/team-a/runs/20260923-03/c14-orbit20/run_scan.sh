#!/bin/sh
cd c14x
export C14X_STRONG=wl,aa C14X_AA_PAIRS=01:10,01:12,02:13,03:12,10:21,12:21,12:23,20:31,21:30,21:32,23:32
/opt/homebrew/bin/python3 o20_scan.py H1H1_pp 20 0101,0101 1,1 6 ../out/scan_H1H1_pp.jsonl 4000 90
/opt/homebrew/bin/python3 o20_scan.py H1H1_pm 20 0101,0101 1,-1 6 ../out/scan_H1H1_pm.jsonl 4000 90
/opt/homebrew/bin/python3 o20_cross.py ../witness_in/disc_cross_20_input.jsonl ../out/cross_R14Xplus.jsonl pp 1 60
