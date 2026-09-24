#!/bin/sh
# Run 04: second-kernel replays of the top bins left open by the run-03 interruption
# (kernel2b.log stopped after K6).  Run from the rd-zone-2 directory.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_kernel2.py"
$P weights/W12_T10.json certs/bins_K7_top.txt certs/K7_top.json
$P weights/W12_T9.75.json certs/bins_K8_top.txt certs/K8_top.json
$P weights/W10_T12.5.json certs/bins_K4b_top.txt certs/K4b_top.json
