#!/bin/sh
# Run 04: third-kernel replays, process 3 (from rd-zone-2/).  Weight A: remaining used tail bins.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 r04/rdz4_kernel3.py"
$P r04/weights/WA_9x8_105.json r04/certs/bins_WA_tail3.txt r04/certs/WA_tail3.json
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_tail_rest.txt r04/certs/WA_tail.json
$P r04/weights/WA_9x8_105.json r04/k3bins/WA_tail2_rest.txt r04/certs/WA_tail2.json
