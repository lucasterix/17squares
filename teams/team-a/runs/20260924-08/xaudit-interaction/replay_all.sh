#!/bin/zsh
# Auditor's full replay (non-author).  Expected final lines are listed in REPORT.md.
P=/opt/homebrew/bin/python3
$P xa_lemma.py            # XA LEMMA PASS
$P xa_w14.py              # XA W14 PASS
$P xa_cuts.py             # XA CUTS PASS
$P xa_controls.py         # XA CONTROLS PASS
$P xa_extra.py            # three further round-1 witnesses (extension)
$P xa_tp_poscontrol.py    # XA TP POSCONTROL PASS
zsh run_xa_tp.sh          # 12 x XA TP EXCLUDED in out/xa_tp_*.log (two lanes, ~12 min wall)
$P xa_tp.py si12_0102 497689/1280000 497689/1280000 -1 -1   # XA TP EXCLUDED
