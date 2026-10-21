#!/bin/sh
# Replays every theorem checker of rd-zone-2 (fast; certificates are read, not recomputed).
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3"
$P rdz_k3.py
$P rdz_count.py ZC 19/2 weights/W12_T9.5.json certs/T95_abc.json certs/T95_d.json
$P rdz_count.py KW 8 39/4 weights/W12_T9.75.json certs/K8_low.json certs/K8_top.json
$P rdz_count.py KW 7 10 weights/W12_T10.json certs/K7_low.json certs/K7_top.json
$P rdz_count.py KW 6 52/5 weights/W12_T10.4.json certs/K6.json
$P rdz_count.py KW 5 559/50 weights/W10_T11.18.json certs/K5_low.json certs/K5_top.json
$P rdz_count.py KW 4 25/2 weights/W10_T12.5.json certs/K4b_low.json certs/K4b_top.json
$P rdz_count.py KW 3 33/2 weights/W10_T16.5.json certs/K3_T16.5.json
for w in witness_cover_T10.25.json witness_cover_T10.5.json witness_cover_T11.json witness_cover_T11.5.json witness_cover_T12.json; do
  $P rdz_cover_check.py $w
done
$P rdz_obstr45.py
$P rdz_cm9x.py
