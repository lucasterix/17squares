#!/bin/sh
# Run 04: refinement bins for weight A (split coarse tail bins).  Run from rd-zone-2/.
env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz_cert.py r04/weights/WA_9x8_105.json r04/certs/bins_WA_tail2.txt r04/certs/WA_tail2.json
