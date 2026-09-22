"""Rotated-frame variant (all squares tilted, SAME sign, narrow band) -- Fraction-only certificate.
THEOREM (rotated five-chain).  If all N>=17 tilts lie in [a,b] with 0<=a<=b<=45deg, put
phi=(a+b)/2, eta=(b-a)/2.  In the frame rotated by phi every square has an inscribed
phi-rotated box of side >= 1/w(eta) (Lemma box applied in that frame), and its centre lies in
the phi-rotated square of side L - w(t) (containment), whose extent along either rotated axis
is (L - w(t)) w(phi) <= (L - w(a)) w(phi).  A 5-element x'-chain therefore needs
(L - w(a)) w(phi) >= 4/w(eta).  If  (L - w(a)) w(phi) < 4/w(eta)  then, by the interval-graph
argument of FIVE_CHAIN.tex verbatim in the rotated frame, N <= 16.
Certified instances at L = V:
  (R1) [a,b] = [7.3, 7.6] deg  -> excluded   (reaches beyond the five-chain limit 7.45 for all-tilted same-sign)
  (R2) [a,b] = [3, 6] deg      -> excluded   (subsumed by the five-chain theorem; consistency)
  (R3) CONTROL [6, 8] deg      -> condition FAILS (must print False)
"""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_trig import w_enc

V = F(11689, 2500)

def excluded(a, b, L):
    a, b = F(a), F(b)
    phi = (a + b) / 2; eta = (b - a) / 2
    wa_lo, wa_hi = w_enc(a); wphi_lo, wphi_hi = w_enc(phi); weta_lo, weta_hi = w_enc(eta)
    lhs_hi = (L - wa_lo) * wphi_hi          # upper bound of (L - w(a)) w(phi)
    rhs_lo = 4 / weta_hi                     # lower bound of 4/w(eta)
    return lhs_hi < rhs_lo, lhs_hi, rhs_lo

def main():
    ok = True
    for name, a, b, expect in (("R1 [7.3,7.6]", F(73,10), F(76,10), True),
                               ("R2 [3,6]", 3, 6, True),
                               ("R3 CONTROL [6,8]", 6, 8, False)):
        res, lhs, rhs = excluded(a, b, V)
        good = (res == expect); ok &= good
        print("  [%s] (V-w(a))w(phi) <= %.6f  vs  4/w(eta) >= %.6f : excluded=%s (expected %s) -> %s"
              % (name, float(lhs), float(rhs), res, expect, "OK" if good else "MISMATCH"))
    print("VERDICT:", "ALL PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
