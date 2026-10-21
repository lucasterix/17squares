#!/bin/sh
# Further second-kernel replays (top bins).
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_kernel2.py"
$P weights/W12_T10.4.json certs/bins_K6.txt certs/K6.json
$P weights/W12_T10.json certs/bins_K7_top.txt certs/K7_top.json
$P weights/W12_T9.75.json certs/bins_K8_top.txt certs/K8_top.json
$P weights/W10_T12.5.json certs/bins_K4b_top.txt certs/K4b_top.json
$P weights/W12_T9.5.json certs/bins_T95_d.txt certs/T95_d.json
