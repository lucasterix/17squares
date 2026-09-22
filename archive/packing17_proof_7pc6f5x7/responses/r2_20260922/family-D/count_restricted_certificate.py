"""Count-restricted corollary of the five-chain theorem -- Fraction-only certificate.
   L >= 2 + min(m,3)/w(b) + (3-min(m,3))/w(delta)   when at most m squares have |t|>delta, all |t|<=b.
Certified instances (against V = 11689/2500):
  (K1) delta = 1/64 rad, m = 2, b = 11.7 deg  -> bound > V  (15 tilts <= 1/64 rad force a tilt > 11.7 deg)
  (K2) delta = 3 deg,    m = 2, b = 10 deg    -> bound > V
  (K3) delta = 1 deg,    m = 2, b = 11.5 deg  -> bound > V
  (K4) negative control: delta = 1/64 rad, m = 2, b = 12 deg -> bound < V (must FAIL)
"""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_trig import w_enc, cos_enc, sin_enc, rdown, rup

V = F(11689, 2500)

def w_enc_rad(x):
    """enclosure of w(x) for rational radians x in [0,1]"""
    clo, chi = cos_enc(x); slo, shi = sin_enc(x)
    return rdown(clo + slo), rup(chi + shi)

def bound_lo(m, wd_hi, wb_hi):
    mm = min(m, 3)
    return 2 + mm / wb_hi + (3 - mm) / wd_hi

def main():
    ok = True
    w64 = w_enc_rad(F(1, 64))
    cases = [("K1 delta=1/64rad m=2 b=11.7", w64, w_enc(F(117,10)), 2, True),
             ("K2 delta=3deg m=2 b=10", w_enc(3), w_enc(10), 2, True),
             ("K3 delta=1deg m=2 b=11.5", w_enc(1), w_enc(F(23,2)), 2, True),
             ("K4 CONTROL delta=1/64rad m=2 b=12 (expect below V)", w64, w_enc(12), 2, False)]
    for name, wd, wb, m, expect in cases:
        lo = bound_lo(m, wd[1], wb[1])
        res = lo > V
        good = (res == expect)
        ok &= good
        print("  [%s] bound >= %.9f  vs V = %.6f : %s  (expected %s) -> %s"
              % (name, float(lo), float(V), res, expect, "OK" if good else "MISMATCH"))
    print("VERDICT:", "ALL PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
