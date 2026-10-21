#!/bin/sh
# Run 04: third-kernel replays, process 4 (from rd-zone-2/).  Weight B: remaining tail bins.
env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 r04/rdz4_kernel3.py r04/weights/WB_95x8_10.json r04/k3bins/WB_tail_rest.txt r04/certs/WB_tail.json
