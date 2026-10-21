#!/bin/sh
# xaudit-area-scope replay (auditor's own code; stdlib only; never python -O). Run from this directory.
set -e
P=/opt/homebrew/bin/python3
export PYTHONDONTWRITEBYTECODE=1
$P xa_kernel.py | tail -1        # XA KERNEL SELFTEST PASS
$P xa_m1.py | tail -1            # XA M1 CHECK PASS
$P xa_m1x.py | tail -1           # XA M1X CHECK PASS   (auditor's extension)
$P xa_ug.py | tail -1            # XA UG CHECK PASS
$P xa_m3.py | tail -1            # XA M3 CHECK PASS
$P xa_map.py | tail -1           # XA MAP CHECK PASS   (about 4 minutes)
