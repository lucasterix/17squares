#!/bin/sh
cd c14x
export C14X_STRONG=wl,aa C14X_AA_PAIRS=01:10,01:12,02:13,03:12,10:21,12:21,12:23,20:31,21:30,21:32,23:32
/opt/homebrew/bin/python3 o20_scan.py H1H1_mm 20 0101,0101 -1,-1 6 ../out/scan_H1H1_mm.jsonl 4000 90
/opt/homebrew/bin/python3 o20_scan45.py H1H1_pp 0101,0101 1,1 ../out/scan45_H1H1_pp.jsonl
/opt/homebrew/bin/python3 o20_scan45.py H1H1_pm 0101,0101 1,-1 ../out/scan45_H1H1_pm.jsonl
