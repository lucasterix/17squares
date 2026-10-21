#!/bin/sh
# area-scope replay (from this directory; stdlib only; never python -O)
set -e
P=/opt/homebrew/bin/python3
export PYTHONDONTWRITEBYTECODE=1
$P as_kernel.py | tail -1
$P as_map.py > as_map.out && tail -6 as_map.out          # map + E1 control PASS
$P as_m1_gap.py | tail -1                                # M1 GAP-FAMILY OBSTRUCTION CHECK PASS
$P as_ug.py | tail -1                                    # UG CHECK PASS
$P as_m3_margins.py | tail -1                            # M3 MARGINS CHECK PASS
$P as_controls.py | tail -1                              # AREA-SCOPE CONTROLS: ALL PASS
