"""Exact certificates for the two small-tilt reductions of C14
(FOURTEEN.tex, Theorems 5.1 and 5.4).

Theorem 5.1 (sixteen cores).  Let s' be rational with V/5 < s' <= s.  If
sixteen squares of an admissible packing in [0,L]^2, L <= V, have
ell(t) >= s', then the seventeenth has f(w) := w - gamma (w^2-1) <= V - 4 s'.

Theorem 5.4 (fifteen cores, TA1 at scale s').  Let s' be rational with
V/5 < s' <= s, d' = V - 4 s', D' = V - 3 s'.  If fifteen squares have
ell(t) >= s' and the other two have widths <= W, where
    f(W) > d',   2 f(W) > D',   f(W) + 1/W > D',
no such packing exists.

Rows certified here: for each small-tilt bound tau (degrees) a rational
s' <= ell(tau) (lower enclosure), and the largest tilt bound T (degrees, on a
0.01-degree grid, checked with an upper enclosure of w(T)) for which the
hypotheses hold.  Everything is Fraction arithmetic; the degree grid and the
float columns are labels only.

Replay:  /opt/homebrew/bin/python3 reductions_cert.py
Expected last line:  REDUCTIONS_CERT PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import (V, S, GAMMA, rad_bounds_deg, cos_lo, cos_hi, sin_lo, sin_hi,  # noqa: E402
                       w_bounds_deg, f_of_w)


def ell_lo_deg(deg):
    """Lower bound of ell(t) = cos t + sin t - 2 sin t cos t at t = deg degrees.
    ell is decreasing on [0, pi/4] (ell' = (cos t - sin t)(1 - 2 w) <= 0), so
    ell(t) >= ell(t_hi) where t_hi is the upper enclosure of the angle; and at a
    fixed rational angle u, ell(u) >= cos_lo(u) + sin_lo(u) - 2 sin_hi(u) cos_hi(u)."""
    _, thi = rad_bounds_deg(deg)
    return cos_lo(thi) + sin_lo(thi) - 2 * sin_hi(thi) * cos_hi(thi)


def round_down(x, den=10 ** 6):
    return F((x.numerator * den) // x.denominator, den)


def check_sixteen(sp, T_deg):
    """Hypotheses of Thm 5.1 contradiction for 17th square of tilt <= T."""
    _, whi = w_bounds_deg(T_deg)
    return V / 5 < sp <= S and f_of_w(whi) > V - 4 * sp


def check_fifteen(sp, T_deg):
    _, whi = w_bounds_deg(T_deg)
    W = whi
    dp, Dp = V - 4 * sp, V - 3 * sp
    fW = f_of_w(W)
    return V / 5 < sp <= S and fW > dp and 2 * fW > Dp and fW + 1 / W > Dp


def max_T(check, sp, lo=F(0), hi=F(45), step=F(1, 100)):
    """Largest T on the step grid in [lo,hi] with check(sp,T) true, given that
    the check is monotone (true for small T).  Monotonicity is only used to
    find the row; each reported row is re-checked exactly."""
    best = None
    t = lo
    while t <= hi:
        if check(sp, t):
            best = t
        else:
            if best is not None:
                break
        t += step
    return best


def main():
    # Taylor bound used for s itself (as in TOKEN_STRUCTURE): ell(1/64) >= 1548095/1572864 > s
    assert F(1548095, 1572864) > S
    taus = [F(9, 10), F(1), F(3, 2), F(2), F(5, 2), F(3), F(7, 2), F(4)]
    rows16, rows15 = [], []
    for tau in taus:
        sp = round_down(min(ell_lo_deg(tau), S))
        assert sp <= ell_lo_deg(tau) and sp <= S
        T16 = max_T(check_sixteen, sp)
        T15 = max_T(check_fifteen, sp)
        if T16 is not None:
            assert check_sixteen(sp, T16)
        if T15 is not None:
            assert check_fifteen(sp, T15)
        rows16.append({"tau_deg": str(tau), "s_prime": str(sp), "d_prime": str(V - 4 * sp),
                       "T_max_deg_grid": None if T16 is None else str(T16)})
        rows15.append({"tau_deg": str(tau), "s_prime": str(sp), "D_prime": str(V - 3 * sp),
                       "T_max_deg_grid": None if T15 is None else str(T15)})
    # also the pure official-scale fifteen-core reference (sanity: W = 121/100 of Cor. thirteen)
    W = F(121, 100)
    fW = f_of_w(W)
    ref = (fW > V - 4 * S, 2 * fW > V - 3 * S, fW + 1 / W > V - 3 * S)
    assert all(ref)
    # sixteen-core at the official scale: every seventeenth square is excluded (M1)
    sqrt2_lo = F(14142135, 10 ** 7)
    assert sqrt2_lo * sqrt2_lo < 2
    # f(w) >= f(sqrt2) = sqrt2 - gamma > sqrt2_lo - gamma  (f decreasing), and d = V - 4 s
    m1_margin = sqrt2_lo - GAMMA - (V - 4 * S)
    assert m1_margin > 0
    out = {"sixteen_core_rows": rows16, "fifteen_core_rows": rows15,
           "official_scale_M1_margin_lower_bound": str(m1_margin)}
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "reductions_cert.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("tau(deg)  s'(rat, 6 dp)  T16(deg)  T15(deg)")
    for r16, r15 in zip(rows16, rows15):
        print(r16["tau_deg"], float(F(r16["s_prime"])), r16["T_max_deg_grid"], r15["T_max_deg_grid"])
    print("M1 margin (official scale) >=", float(m1_margin))
    print("REDUCTIONS_CERT PASS")


if __name__ == "__main__":
    main()
