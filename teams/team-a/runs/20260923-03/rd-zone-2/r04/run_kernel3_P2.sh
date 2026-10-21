#!/bin/sh
# Run 04: third-kernel replays, process 2 (from rd-zone-2/).  Weight A: key bins, [8,9] last.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 r04/rdz4_kernel3.py"
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_plat_a.txt r04/certs/WA_plateau.json
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_tail_key.txt r04/certs/WA_tail.json
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_tail2_key.txt r04/certs/WA_tail2.json
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_plat_b.txt r04/certs/WA_plateau.json
