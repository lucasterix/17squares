"""c13_cert.py -- exact row certificates for the regime R-C (family A-13, worker thirteen-core).

Every function below returns an exact verdict (fractions.Fraction only) for ONE
row of a sufficient criterion proved in THIRTEEN.txt.  A certified row
excludes a whole closed orthant of tilt bounds (monotonicity: THIRTEEN.txt
Section 2.0).  Tilt bounds are rational numbers of degrees, except the
A-threshold delta = 1/64 rad, which is an exact rational number of radians.

Criteria (see THIRTEEN.txt for statements and proofs):
  nurp_row  : Theorem 2.4 (NU-RP), per-rank reflected probes, at most four
              tilts > 1/64 rad.  CONDITIONAL on the RP4 argument (thm:four of
              CHORD_CORE_THEOREM.tex; Team-A audited SOUND, not master-accepted).
  nuff1_row : Theorem 2.3 (NU-FF1), per-rank single grid, at most three tilts
              > delta.  Uses only the five-chain lemma (FC1) and the FF1 argument.
  t15nu_row : Theorem 2.2 (T15-NU), TA1 at scale s' with two unequal widths.
  t16_row   : Theorem 5.2 of FOURTEEN.tex (sixteen cores with insets), replayed.
  fc1_row   : FC1 chain inequality with the three largest tilts.

Enclosure directions: w upper bounds at upper angles (k13.w_hi_deg);
box sides, chord-interval lengths ell_H (decreasing in w for H > 1/2) and zones
are LOWER bounds obtained from w upper bounds and rounded down; wall
excesses e_H (convex in w, e_H(1) = 0) are UPPER bounds max(0, e_H(w_hi))
rounded up.
"""
import itertools
import os
import sys
from fractions import Fraction as F
from functools import lru_cache

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k13 import (V, GAMMA, S_CORE, SQRT2_LO, rdown, rup, w_hi_deg, rad_iv, ell, e_end,  # noqa: E402
                 W_DELTA_HI, DELTA_RAD)

ONE = F(1)


@lru_cache(maxsize=None)
def WHI(key):
    """Upper bound of w for a tilt bound.  key = ('rad', q) or ('deg', q)."""
    kind, q = key
    if kind == 'rad':
        assert q == DELTA_RAD
        return W_DELTA_HI
    return w_hi_deg(q)


def D(x):
    return ('deg', F(x))


DELTA = ('rad', DELTA_RAD)


def box_lo(key):
    return rdown(1 / WHI(key))


def best_window(lower, upper, smax, smin=F(0)):
    """lower, upper: lists of (c0, c1) meaning c0 + c1*S.  Maximise
    width(S) = min_upper - max_lower over smin < S <= smax (concave piecewise
    linear; the maximum is at smax or at an intersection of two lines).
    Returns (S, width) with S rounded down to 1e-9 when that keeps width > 0."""
    lines = lower + upper
    cands = {smax}
    for (a0, a1), (b0, b1) in itertools.combinations(lines, 2):
        if a1 != b1:
            x = (b0 - a0) / (a1 - b1)
            if smin < x < smax:
                cands.add(x)

    def width(S):
        return min(u0 + u1 * S for u0, u1 in upper) - max(l0 + l1 * S for l0, l1 in lower)
    best = max(cands, key=width)
    wb = width(best)
    if wb > 0:
        r = F((best.numerator * 10 ** 9) // best.denominator, 10 ** 9)
        if smin < r <= smax and width(r) > 0:
            best, wb = r, width(r)
    return best, wb


def pins(B):
    """Centre ranges of the chain slots 2,3,4 from box-side lower bounds B (slot order)."""
    Pm = [1 + B[0] / 2, 1 + B[0] + B[1] / 2, 1 + B[0] + B[1] + B[2] / 2]
    Pp = [V - 1 - B[2] - B[1] - B[0] / 2, V - 1 - B[2] - B[1] / 2, V - 1 - B[2] / 2]
    return Pm, Pp


# ---------------------------------------------------------------- NU-RP (Thm 2.4)
def nurp_row(bounds, H=ONE, detail=False):
    """bounds: 4 tilt-bound keys for the ranks 1..4 (nonincreasing).  A squares: tilt <= 1/64 rad.
    Returns (ok, min_width, info)."""
    assert len(bounds) == 4
    ws = [WHI(k) for k in bounds]
    assert all(ws[i] >= ws[i + 1] for i in range(3)), "bounds must be nonincreasing"
    assert H <= 1 and 5 * H > V
    R = V - 4 * H
    wd = W_DELTA_HI
    a = rdown(1 / wd)
    betas = [rdown(1 / w) for w in ws]
    assert all(a >= b for b in betas)
    if not (2 + a + betas[0] + betas[1] > V):
        return False, None, {"fail": "chain"}
    SA = rdown(ell(H, wd))
    EA = max(F(0), rup(e_end(H, wd)))
    ZH = [rdown(ell(H, w) / 2) for w in ws]
    ZR = [rdown(ell(R, w) / 2) for w in ws]
    assert all(z > 0 for z in ZH + ZR)
    worst = None
    cases = []
    for X in range(4):
        rest = [i for i in range(4) if i != X]
        if 2 + sum(betas[i] for i in rest) > V:
            cases.append({"Qstar": X + 1, "pruned_by_chain": True})
            continue
        SX = rdown(ell(R, ws[X]))
        smax = min(ONE, SA, SX)
        E = max(EA, rup(e_end(R, ws[X])), F(0))
        for perm in itertools.permutations(rest):
            B = [betas[i] for i in perm]
            Z = [ZH[perm[0]], ZH[perm[1]], ZR[perm[2]]]
            Pm, Pp = pins(B)
            lower = [(V - 1 + E, F(-3))] + [(Pp[k] - Z[k], F(-(k + 1))) for k in range(3)]
            upper = [(F(0), F(1))] + [(Pm[k] + Z[k], F(-(k + 1))) for k in range(3)]
            S, wdt = best_window(lower, upper, smax)
            cases.append({"Qstar": X + 1, "slots": [p + 1 for p in perm], "S": S, "E": E, "width": wdt})
            if worst is None or wdt < worst:
                worst = wdt
    if worst is None:
        # every triple of T squares is excluded from the chain interior by the chain
        # inequality, while the interior must consist of three T squares: no five-chain
        # can exist, contradicting the five-chain lemma.  The row is certified.
        ok = True
    else:
        ok = worst > 0
    info = {"a": a, "betas": betas, "H": H, "cases": cases} if detail else {}
    return ok, worst, info


# ---------------------------------------------------------------- NU-FF1 (Thm 2.3)
def nuff1_row(delta_key, bounds, detail=False):
    """At most three tilts > delta; the three T tilts (ranks 1..3) bounded by `bounds`."""
    assert len(bounds) == 3
    wd = WHI(delta_key)
    sigma = rdown(1 / wd)
    room = V - 4 * sigma
    if not (5 * sigma > V and F(1, 2) < room < 1):
        return False, None, {"fail": "C4"}
    ws = [WHI(k) for k in bounds]
    assert all(ws[i] >= ws[i + 1] for i in range(2)) and ws[2] >= wd
    betas = [rdown(1 / w) for w in ws]
    if not (2 + sigma + betas[0] + betas[1] > V):
        return False, None, {"fail": "C1"}
    zs = [rdown(ell(room, w) / 2) for w in ws]
    worst = None
    cases = []
    for perm in itertools.permutations(range(3)):
        B = [betas[i] for i in perm]
        Z = [zs[i] for i in perm]
        Pm, Pp = pins(B)
        lower = [(V - 1, F(-3))] + [(Pp[k] - Z[k], F(-(k + 1))) for k in range(3)]
        upper = [(F(0), F(1))] + [(Pm[k] + Z[k], F(-(k + 1))) for k in range(3)]
        S, wdt = best_window(lower, upper, sigma)
        cases.append({"slots": [p + 1 for p in perm], "S": S, "width": wdt})
        if worst is None or wdt < worst:
            worst = wdt
    info = {"sigma": sigma, "room": room, "betas": betas, "cases": cases} if detail else {}
    return worst > 0, worst, info


# ---------------------------------------------------------------- T15-NU (Thm 2.2)
def ell1_lo(key):
    """Lower bound of ell(t) = w - sin 2t = ell_1(w) (decreasing in w) at the tilt bound."""
    return rdown(ell(ONE, WHI(key)))


def t15nu_row(tau_key, T1_key, T2_key):
    """Fifteen squares with tilt <= tau (hence ell >= s'), the other two with tilts <= T1, T2."""
    sp = rdown(min(ell1_lo(tau_key), S_CORE))
    if not (V / 5 < sp <= S_CORE):
        return False, {"fail": "scale"}
    dp, Dp = V - 4 * sp, V - 3 * sp
    W1, W2 = WHI(T1_key), WHI(T2_key)
    assert W1 >= W2
    f1, f2 = ell(GAMMA, W1), ell(GAMMA, W2)       # f decreasing -> lower bounds
    ok = f1 > dp and f1 + f2 > Dp and (f1 + f2) / 2 + 1 / W1 > Dp
    return ok, {"s_prime": sp, "f1": f1, "f2": f2, "D_prime": Dp}


# ---------------------------------------------------------------- T16 (FOURTEEN Thm 5.2), replay
def t16_params(tau_deg):
    tau_deg = F(tau_deg)
    _, thi = rad_iv(tau_deg)                      # tau_hi >= tau >= sin tau
    sp = rdown(min(ell1_lo(D(tau_deg)), S_CORE))
    dp = V - 4 * sp
    io = (1 - sp) / 2
    sig = 1 - dp * thi
    hyp = (V / 5 < sp <= S_CORE and (1 - dp) / thi > sp + dp and sig > 0 and V - 2 * sp - 2 * io < 3 * sig)
    g = max(V - sp - io - 3 * sig, V - 2 * sp - 2 * io - 2 * sig)
    return hyp, g, sp


def t16_row(tau_deg, T_key):
    """Sixteen tilts <= tau and the seventeenth <= T excluded iff f(w_hi(T)) > g."""
    hyp, g, sp = t16_params(tau_deg)
    if not hyp:
        return False
    return ell(GAMMA, WHI(T_key)) > g


def m1plus_all(tau_deg):
    """Sixteen tilts <= tau excluded outright iff g < sqrt2 - gamma (<= f(w) for every w)."""
    hyp, g, sp = t16_params(tau_deg)
    return hyp and g < SQRT2_LO - GAMMA


# ---------------------------------------------------------------- FC1 (three largest tilts)
def fc1_row(T1_key, T2_key, T3_key):
    """t1 <= T1, t2 <= T2, t3 <= T3 excluded iff sum of box-side lower bounds + 2 > V."""
    return box_lo(T1_key) + box_lo(T2_key) + box_lo(T3_key) + 2 > V


# ---------------------------------------------------------------- search helpers (discovery device)
def grid_max(pred, lo, hi, step=F(1, 100)):
    """Largest x on the grid lo + n*step, x <= hi, with pred(x) true, assuming pred monotone
    (true below a threshold).  Bisection is a SEARCH device; the returned value is re-checked
    exactly by the caller.  Returns None if pred(lo) is false."""
    if not pred(lo):
        return None
    n_hi = int((hi - lo) / step)
    if pred(lo + n_hi * step):
        return lo + n_hi * step
    a, b = 0, n_hi
    while b - a > 1:
        m = (a + b) // 2
        if pred(lo + m * step):
            a = m
        else:
            b = m
    return lo + a * step
