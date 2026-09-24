#!/bin/sh
# Auditor replay (from this directory).  Python 3.14 standard library; never python -O.
# Re-certification from scratch (about 45 CPU minutes on a loaded machine, <= 2 processes):
#   python3 xa_run.py jobs_P1.txt 1100 ; python3 xa_run.py jobs_P2.txt 1100   (repeat until "ALL JOBS COMPLETE";
#   writes certs/*.jsonl; the checker reads .jsonl and .jsonl.gz)
P="env PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3"
W=../../20260923-03/rd-zone-2/r04/weights
shasum -a 256 -c certs/SHA256SUMS | grep -v ': OK$' ; echo "certificate files checked against certs/SHA256SUMS"
$P xa_test_kernel.py $W/WA_9x8_105.json 20
$P xa_test_kernel.py $W/WB_95x8_10.json 10
$P xa_profile.py
$P xa_controls.py
$P xa_witness_18_19.py
$P xa_witness_pw.py
$P xa_check_prod_tangents.py
$P xa_negctl.py
