"""xaudit-fourteen-core: independent exact replay of M1+ (Cor. 5.3), of the
sixteen-core inset bound (Thm 5.2) rows and the fifteen-core TA1(s') rows
(Thm 5.4) quoted in C14-MAP.  Own kernel xa_kernel.py (Machin pi, Lagrange
remainders); the producer's code is not imported.

For each tau (degrees) the s' used is the producer's rational (read from the
table below, typed in from c14_map.json) and is re-verified here:
V/5 < s' <= s and s' <= ell_lo(tau) (own lower bound).

Theorem 5.2 row (tau, T16): hypotheses H1,H2,H3 with tau_hi = upper enclosure
of tau in radians (|sin theta| <= theta <= tau_hi), g = max(g_wall, g_int);
T16 = 45 means g < sqrt2 - gamma (checked as (g+gamma)^2 < 2); else
f(w_hi(T16)) > g.
Theorem 5.4 row (tau, T15): W = w_hi(T15): f(W) > d', 2 f(W) > D',
f(W) + 1/W > D'.
Monotonicity (the reported T certifies every smaller tilt): w increasing in
t, f decreasing in w (w >= 1 > 1/(2 gamma)), 1/W decreasing.
Informative (not needed for soundness): whether the next 0.01-degree grid
value already fails.

Replay: /opt/homebrew/bin/python3 xa_reductions.py
Expected last line: XA_REDUCTIONS PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xa_kernel import V, S, GAMMA, rad, w_hi_deg, ell_lo_deg, f  # noqa: E402

# (tau_deg, s_prime, T16 or None, T15 or None) -- values claimed in C14-MAP
ROWS = [
    (F(9, 10), F(984173, 10 ** 6), F(45), F(1381, 100)),
    (F(1), F(614, 625), F(45), F(27, 2)),
    (F(5, 4), F(977957, 10 ** 6), F(45), F(318, 25)),
    (F(13, 10), F(488533, 500000), F(4313, 100), F(1257, 100)),
    (F(7, 5), F(975283, 10 ** 6), F(197, 5), F(613, 50)),
    (F(3, 2), F(486749, 500000), F(149, 4), F(239, 20)),
    (F(2), F(964533, 10 ** 6), F(3037, 100), F(523, 50)),
]
# rows whose s' is recomputed here (s' := floor_1e-6(ell_lo)) because the
# producer's value was not typed in; the claimed T values are then checked
EXTRA = [
    (F(7, 4), F(3340, 100), F(1120, 100)),
    (F(9, 4), F(2771, 100), F(973, 100)),
    (F(5, 2), F(2527, 100), F(901, 100)),
    (F(11, 4), F(2294, 100), F(830, 100)),
    (F(14, 5), F(2249, 100), F(816, 100)),
    (F(3), F(2069, 100), F(760, 100)),
    (F(31, 10), F(1980, 100), F(733, 100)),
]


def floor6(x):
    return F((x.numerator * 10 ** 6) // x.denominator, 10 ** 6)


def sixteen(tau, sp):
    _, thi = rad(tau)
    dp = V - 4 * sp
    io = (1 - sp) / 2
    sig = 1 - dp * thi
    H = (V / 5 < sp <= S, (1 - dp) / thi > sp + dp, sig > 0, V - 2 * sp - 2 * io < 3 * sig)
    gw = V - sp - io - 3 * sig
    gi = V - 2 * sp - 2 * io - 2 * sig
    return all(H), max(gw, gi), (gw, gi)


def all_excluded(g):
    # g < sqrt2 - gamma  <=>  g + gamma < sqrt2  <=> (g+gamma)^2 < 2 (g+gamma>0)
    return g + GAMMA > 0 and (g + GAMMA) ** 2 < 2


def fifteen_ok(sp, T):
    W = w_hi_deg(T)
    dp, Dp = V - 4 * sp, V - 3 * sp
    fw = f(W)
    return V / 5 < sp <= S and fw > dp and 2 * fw > Dp and fw + 1 / W > Dp


def main():
    out = {}
    # ---- M1+ : tau = 32/25 degrees, s' = 977423/10^6
    tau = F(32, 25)
    sp = F(977423, 10 ** 6)
    assert sp <= ell_lo_deg(tau)
    ok, g, (gw, gi) = sixteen(tau, sp)
    assert ok and all_excluded(g)
    assert g < F(7382202, 10 ** 7)
    out["M1plus"] = {"tau_deg": "32/25", "s_prime": str(sp), "g_wall": float(gw), "g_int": float(gi),
                     "g": float(g), "sqrt2_minus_gamma_minus_g_approx": 1.4142135623730951 - float(GAMMA) - float(g),
                     "ell_lo_minus_sp": float(ell_lo_deg(tau) - sp)}
    # does the same hold at 1.29 deg? (informative)
    t2 = F(129, 100)
    sp2 = floor6(min(ell_lo_deg(t2), S))
    ok2, g2, _ = sixteen(t2, sp2)
    out["M1plus_at_1.29deg_informative"] = bool(ok2 and all_excluded(g2))
    rows = []
    for (tau, sp, T16, T15) in ROWS + [(t, None, a, b) for (t, a, b) in EXTRA]:
        if sp is None:
            sp = floor6(min(ell_lo_deg(tau), S))
        assert V / 5 < sp <= S and sp <= ell_lo_deg(tau), tau
        ok, g, _ = sixteen(tau, sp)
        assert ok, tau
        r = {"tau": str(tau), "s_prime": str(sp)}
        if T16 == 45:
            assert all_excluded(g), tau
            r["T16"] = "all"
        else:
            assert f(w_hi_deg(T16)) > g, tau
            r["T16"] = str(T16)
            r["T16_next_fails"] = not (f(w_hi_deg(T16 + F(1, 100))) > g)
        assert fifteen_ok(sp, T15), tau
        r["T15"] = str(T15)
        r["T15_next_fails"] = not fifteen_ok(sp, T15 + F(1, 100))
        rows.append(r)
    out["rows"] = rows
    for r in rows:
        print(r)
    print("M1+", out["M1plus"])
    print("M1+ also at 1.29 deg (informative):", out["M1plus_at_1.29deg_informative"])
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "xa_reductions.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("XA_REDUCTIONS PASS")


if __name__ == "__main__":
    main()
