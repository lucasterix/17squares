"""Exact coverage table for C14 from the small-tilt reductions
(FOURTEEN.tex Thm 5.2 = sixteen-core inset, Thm 5.4 = fifteen-core TA1(s')).

For tau on a 0.05-degree grid it certifies:
  T16(tau): no packing at L <= V has sixteen tilts <= tau and a
            seventeenth tilt <= T16 (T16 = 45 means: no packing with
            sixteen tilts <= tau at all);
  T15(tau): no packing at L <= V has fifteen tilts <= tau and the other
            two tilts <= T15.
T-values are on a 0.01-degree grid, found by bisection (search device) and
then re-verified by one exact evaluation at the reported endpoint (the
statement for all smaller tilts follows from f decreasing in w and w
increasing in t).  In C14 terms (t_max >= t_mid >= t_min > 1/64 rad,
t_max > 8.03 deg): t_mid <= tau and t_max <= T16(tau) is excluded;
t_min <= tau and t_max <= T15(tau) is excluded.

Replay:  /opt/homebrew/bin/python3 c14_map.py
Expected last line:  C14_MAP PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import V, S, GAMMA, rad_bounds_deg, w_bounds_deg, f_of_w  # noqa: E402
from sixteen_inset_cert import params, SQRT2_LO, ell_lo_at, round_down  # noqa: E402


def f_lo_at_T(Tdeg):
    _, whi = w_bounds_deg(Tdeg)
    return f_of_w(whi), whi


def bisect_T(pred):
    """largest T in {0,0.01,...,45} with pred(T) true, assuming monotone; None if pred(0) false."""
    lo, hi = 0, 4500
    if not pred(F(0)):
        return None
    if pred(F(45)):
        return F(45)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(F(mid, 100)):
            lo = mid
        else:
            hi = mid
    return F(lo, 100)


def fifteen_pred(sp):
    dp, Dp = V - 4 * sp, V - 3 * sp

    def pred(T):
        fW, W = f_lo_at_T(T)
        return fW > dp and 2 * fW > Dp and fW + 1 / W > Dp
    return pred


def main():
    rows = []
    tau = F(90, 100)
    while tau <= F(320, 100):
        ok16, P = params(tau)
        if ok16:
            g = P["g"]
            if SQRT2_LO - GAMMA > g:
                T16 = F(45)
            else:
                T16 = bisect_T(lambda T: f_lo_at_T(T)[0] > g)
                if T16 is not None:
                    assert f_lo_at_T(T16)[0] > g
        else:
            T16 = None
        _, thi = rad_bounds_deg(tau)
        sp = round_down(min(ell_lo_at(thi), S))
        if V / 5 < sp <= S:
            pred = fifteen_pred(sp)
            T15 = bisect_T(pred)
            if T15 is not None:
                assert pred(T15)
        else:
            T15 = None
        rows.append({"tau_deg": str(tau), "s_prime": str(sp),
                     "T16_deg": None if T16 is None else str(T16),
                     "T15_deg": None if T15 is None else str(T15)})
        tau += F(5, 100)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "c14_map.json"), "w") as fh:
        json.dump(rows, fh, indent=1)
    print("tau_deg  T16_deg  T15_deg")
    for r in rows:
        print("%6.2f  %7s  %7s" % (float(F(r["tau_deg"])),
                                  "-" if r["T16_deg"] is None else "%.2f" % float(F(r["T16_deg"])),
                                  "-" if r["T15_deg"] is None else "%.2f" % float(F(r["T15_deg"]))))
    print("C14_MAP PASS")


if __name__ == "__main__":
    main()
