"""Exact replay (fractions.Fraction only; no floats in any decision).
  /opt/homebrew/bin/python3 replay.py
Checks: (1) exact.py selftest (Team B's exact E1 at L=V admissible, only 10
certified tilts <= 1/64, not in class; a mutation is rejected);
(2) every exact_out/*.json is an admissible 17-square packing in [0,L]^2,
with its certified count of tilts <= 1/64 and exact comparison L vs V."""
import glob, os
from fractions import Fraction as Fr
import exact

here = os.path.dirname(os.path.abspath(__file__))
exact.selftest()
for p in sorted(glob.glob(os.path.join(here, "exact_out", "*.json"))):
    sqs, L = exact.load(p)
    r = exact.check(sqs, L)
    r["tilt_lb_deg_top2"] = exact.tilt_lower_bounds_deg(sqs)[:2]
    r["L_minus_V_float"] = float(L - exact.V)
    print(os.path.basename(p), {k: r[k] for k in ("admissible", "n_tilt_le_1_64_certified", "in_class", "L_le_V",
                                                  "L_float", "L_minus_V_float", "tilt_lb_deg_top2")})
print("REPLAY DONE")
