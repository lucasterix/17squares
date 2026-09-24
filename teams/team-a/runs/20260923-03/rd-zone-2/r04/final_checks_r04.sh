#!/bin/sh
# Run 04 replay (from rd-zone-2/r04/): profile theorem checks, controls, negative controls.
# Certificates are READ (re-certification: ../run_certs_WA.sh style commands in REPORT.md).
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3"
$P rdz4_profile.py spec_regress.json
$P rdz4_profile.py spec_ZB.json
$P rdz4_controls.py spec_ZB.json
echo "negative control (must FAIL with AssertionError):"
$P rdz4_profile.py spec_neg.json 2>&1 | tail -1
$P rdz4_profile.py spec_neg2.json 2>&1 | tail -1
