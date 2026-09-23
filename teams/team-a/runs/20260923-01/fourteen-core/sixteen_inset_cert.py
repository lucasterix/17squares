"""Exact certificate for the sixteen-core INSET theorem (FOURTEEN.tex, Thm 5.2)
and its corollary M1+ (at L <= V at least two tilts exceed tau*).

Theorem 5.2.  Let tau in (0, pi/4], rational s' with V/5 < s' <= ell(tau),
d' = V - 4 s', iota' = (1-s')/2, and a rational tau_hi >= sin(tau) (we use
tau_hi >= tau >= sin tau).  Put sigma' = 1 - d' tau_hi and assume
  (H1) (1 - d')/tau_hi > s' + d',    (H2) sigma' > 0,
  (H3) V - 2 s' - 2 iota' < 3 sigma'.
If sixteen squares of an admissible packing in [0,L]^2, L <= V, have tilt
<= tau, then the seventeenth square has
  f(w) = w - gamma (w^2 - 1) <= g := max(V - s' - iota' - 3 sigma',
                                         V - 2 s' - 2 iota' - 2 sigma').
Since f(w) >= sqrt2 - gamma for every tilt, g < sqrt2 - gamma excludes ALL
seventeenth squares (corollary M1+).  For larger tau the table lists the
largest T (0.01-degree grid) with f(w_hi(T)) > g: sixteen tilts <= tau and a
seventeenth tilt <= T is impossible.

Replay:  /opt/homebrew/bin/python3 sixteen_inset_cert.py
Expected last line:  SIXTEEN_INSET_CERT PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import (V, S, GAMMA, rad_bounds_deg, cos_lo, cos_hi, sin_lo, sin_hi,  # noqa: E402
                       w_bounds_deg, f_of_w)

SQRT2_LO = F(14142135, 10 ** 7)
assert SQRT2_LO ** 2 < 2


def ell_lo_at(t):
    """Lower bound of ell(t) = cos t + sin t - 2 sin t cos t at an exact rational t in [0,1]."""
    return cos_lo(t) + sin_lo(t) - 2 * sin_hi(t) * cos_hi(t)


def round_down(x, den=10 ** 6):
    return F((x.numerator * den) // x.denominator, den)


def params(tau_deg):
    """Returns (ok, dict).  ell is decreasing on [0,pi/4]; the true tau lies in
    [tlo, thi], so ell(tau) >= ell(thi) >= ell_lo_at(thi)."""
    tlo, thi = rad_bounds_deg(tau_deg)
    sp = round_down(min(ell_lo_at(thi), S))
    dp = V - 4 * sp
    iota = (1 - sp) / 2
    sig = 1 - dp * thi
    h1 = (1 - dp) / thi > sp + dp
    h2 = sig > 0
    h3 = V - 2 * sp - 2 * iota < 3 * sig
    h0 = V / 5 < sp <= S
    g_wall = V - sp - iota - 3 * sig
    g_int = V - 2 * sp - 2 * iota - 2 * sig
    g = max(g_wall, g_int)
    return (h0 and h1 and h2 and h3), {"tau_deg": tau_deg, "tau_hi": thi, "s_prime": sp, "d_prime": dp,
                                        "iota_prime": iota, "sigma_prime": sig, "g_wall": g_wall,
                                        "g_int": g_int, "g": g}


def main():
    # 1. official scale sanity (tau = 1/64 rad itself): reproduce Lemma W constants
    thi = F(1, 64)
    sp = S
    dp = V - 4 * sp
    assert (1 - dp) / thi > sp + dp
    # 2. largest tau (0.01 deg grid) for which every seventeenth square is excluded
    tau = F(90, 100)
    best = None
    rows = []
    while tau <= F(5):
        ok, P = params(tau)
        if not ok:
            break
        allT = SQRT2_LO - GAMMA > P["g"]
        if allT:
            best = (tau, P)
        rows.append((tau, P, allT))
        tau += F(1, 100)
    assert best is not None
    tau_star, Pst = best
    # 3. two-parameter rows beyond tau*: largest T with f(w_hi(T)) > g
    table = []
    for tdeg in [F(3, 2), F(2), F(5, 2), F(3), F(7, 2), F(4)]:
        ok, P = params(tdeg)
        if not ok:
            table.append({"tau_deg": str(tdeg), "hypotheses": False})
            continue
        if SQRT2_LO - GAMMA > P["g"]:
            table.append({"tau_deg": str(tdeg), "hypotheses": True, "T_max_deg": "45 (all tilts)"})
            continue
        T = F(0)
        lastok = None
        while T <= F(45):
            _, whi = w_bounds_deg(T)
            if f_of_w(whi) > P["g"]:
                lastok = T
            else:
                break
            T += F(1, 100)
        table.append({"tau_deg": str(tdeg), "hypotheses": True, "g": str(P["g"]),
                      "T_max_deg": None if lastok is None else str(lastok)})
    out = {
        "tau_star_deg_grid": str(tau_star),
        "tau_star_params": {k: str(v) for k, v in Pst.items()},
        "margin_at_tau_star": str(SQRT2_LO - GAMMA - Pst["g"]),
        "official_scale_row": {k: str(v) for k, v in params(F(9, 10))[1].items()},
        "two_parameter_rows": table,
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "sixteen_inset_cert.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("tau* (deg, 0.01 grid) =", tau_star, " s'=", Pst["s_prime"], " g=", float(Pst["g"]),
          " sqrt2-gamma >=", float(SQRT2_LO - GAMMA))
    for r in table:
        print(r)
    print("SIXTEEN_INSET_CERT PASS")


if __name__ == "__main__":
    main()
