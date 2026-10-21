#!/bin/sh
# Run 04: third-kernel replays, process 1 (from rd-zone-2/).  Weight B: plateau + key tail bins.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 r04/rdz4_kernel3.py"
$P r04/weights/WB_95x8_10.json r04/certs/bins_WB_plateau.txt r04/certs/WB_plateau.json
$P r04/weights/WB_95x8_10.json r04/k3bins/WB_tail_key.txt r04/certs/WB_tail.json
