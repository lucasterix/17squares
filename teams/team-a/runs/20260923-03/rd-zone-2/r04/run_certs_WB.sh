#!/bin/sh
# Run 04: exact certificates for weight B (r04/weights/WB_95x8_10.json).  Run from rd-zone-2/.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_cert.py"
$P r04/weights/WB_95x8_10.json r04/certs/bins_WB_tail.txt r04/certs/WB_tail.json
$P r04/weights/WB_95x8_10.json r04/certs/bins_WB_plateau.txt r04/certs/WB_plateau.json
