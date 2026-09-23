#!/bin/sh
# Second-kernel replays (rdz_kernel2.py): identical status, leaf count and leaf hash required.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_kernel2.py"
$P weights/W10_T12.5.json certs/bins_K4b_low.txt certs/K4b_low.json
$P weights/W10_T11.18.json certs/bins_K5_low.txt certs/K5_low.json
$P weights/W12_T10.json certs/bins_K7_low.txt certs/K7_low.json
$P weights/W12_T9.75.json certs/bins_K8_low.txt certs/K8_low.json
$P weights/W12_T9.5.json certs/bins_T95_abc.txt certs/T95_abc.json
$P weights/W10_T11.18.json certs/bins_K5_top.txt certs/K5_top.json
