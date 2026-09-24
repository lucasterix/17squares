#!/bin/sh
# Run 04: exact certificates for weight A (r04/weights/WA_9x8_105.json).  Run from rd-zone-2/.
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_cert.py"
$P r04/weights/WA_9x8_105.json r04/certs/bins_WA_tail.txt r04/certs/WA_tail.json
$P r04/weights/WA_9x8_105.json r04/certs/bins_WA_plateau.txt r04/certs/WA_plateau.json
