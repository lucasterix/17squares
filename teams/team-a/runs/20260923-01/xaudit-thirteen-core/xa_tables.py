"""xa_tables.py -- auditor's own exact replay of the producer's row tables (c13_tables.json):
FC1, T16 (FOURTEEN thm:inset), T15NU (Thm 2.2), NUFF1 and NUFF1_RB (Thm 2.3), NURP (Thm 2.4).
Own kernel (xa_kernel: Machin pi, alternating sin/cos brackets); nothing imported from the
producer.  The producer's c13_tables.json is read as DATA (the claimed rows).

Window test (Theorems 2.3/2.4), own method: the open window in c at spacing S is
    max_i l_i(S) < c < min_j u_j(S),   l_i, u_j affine in S,
so it is nonempty for some S in (0, Smax] iff every pair (i, j) satisfies u_j(S) - l_i(S) > 0,
each an affine inequality in S; eliminating c (Fourier-Motzkin) gives an interval of admissible S,
which is computed exactly; then the window is re-verified at the midpoint S of that interval.

For every row the claimed corner is re-certified (pred true); the claimed optimality on the 0.01
grid (pred false at T + 0.01) is also checked but is NOT needed for soundness.
Replay: /opt/homebrew/bin/python3 xa_tables.py  -> XA_TABLES PASS
"""
import itertools
import json
import os
from fractions import Fraction as F
from functools import lru_cache

from xa_kernel import (V, GAMMA, S as SCORE, rdn, rup, w_hi_deg, rad_hi, ellH, eH,
                       W_DELTA_HI, DELTA_RAD)

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "thirteen-core")
ONE = F(1)
SQRT2_LO = F(14142135623, 10 ** 10)
assert SQRT2_LO ** 2 < 2


@lru_cache(maxsize=None)
def whi(key):
    if key == "delta":
        return W_DELTA_HI
    return w_hi_deg(F(key))


def window_exists(lower, upper, smax):
    """lower/upper: lists of (a0, a1) meaning a0 + a1*S.  Decide exactly whether there is
    S in (0, smax] with max lower < min upper.  Returns (ok, S, width at S)."""
    lo_S, hi_S = F(0), smax          # S > lo_S (strict), S <= hi_S
    lo_strict, hi_strict = True, False
    for (l0, l1), (u0, u1) in itertools.product(lower, upper):
        a0, a1 = u0 - l0, u1 - l1    # need a0 + a1 S > 0
        if a1 == 0:
            if not a0 > 0:
                return False, None, None
        elif a1 > 0:                 # S > -a0/a1
            b = -a0 / a1
            if b >= lo_S:
                lo_S, lo_strict = b, True
        else:                        # S < -a0/a1
            b = -a0 / a1
            if b <= hi_S:
                hi_S, hi_strict = b, True
    if lo_S < hi_S:
        S = (lo_S + hi_S) / 2
    elif lo_S == hi_S and not lo_strict and not hi_strict:
        S = lo_S
    else:
        return False, None, None
    width = min(u0 + u1 * S for u0, u1 in upper) - max(l0 + l1 * S for l0, l1 in lower)
    assert width > 0 and 0 < S <= smax
    return True, S, width


def pins(B):
    Pm = [1 + B[0] / 2, 1 + B[0] + B[1] / 2, 1 + B[0] + B[1] + B[2] / 2]
    Pp = [V - 1 - B[2] - B[1] - B[0] / 2, V - 1 - B[2] - B[1] / 2, V - 1 - B[2] / 2]
    return Pm, Pp


def fc1(T1, T2, T3):
    return sum(rdn(1 / whi(k)) for k in (T1, T2, T3)) + 2 > V


def t15nu(tau, T1, T2):
    sp = min(rdn(ellH(1, whi(tau))), SCORE)
    if not (V / 5 < sp <= SCORE):
        return False
    dp, Dp = V - 4 * sp, V - 3 * sp
    W1, W2 = whi(T1), whi(T2)
    if W2 > W1:
        return False
    f1, f2 = ellH(GAMMA, W1), ellH(GAMMA, W2)
    return f1 > dp and f1 + f2 > Dp and (f1 + f2) / 2 + 1 / W1 > Dp


def nuff1(delta, b):
    """Theorem 2.3; b = [b1, b2, b3] tilt keys (nonincreasing tilts)."""
    wd = whi(delta)
    sigma = rdn(1 / wd)
    room = V - 4 * sigma
    if not (5 * sigma > V and F(1, 2) < room < 1):
        return False, None
    ws = [whi(k) for k in b]
    if not (ws[0] >= ws[1] >= ws[2] >= wd):
        return False, None
    beta = [rdn(1 / w) for w in ws]
    if not (2 + sigma + beta[0] + beta[1] > V):
        return False, None
    z = [rdn(ellH(room, w) / 2) for w in ws]
    worst = None
    for pi in itertools.permutations(range(3)):
        Bs = [beta[i] for i in pi]
        Z = [z[i] for i in pi]
        Pm, Pp = pins(Bs)
        lower = [(V - 1, F(-3))] + [(Pp[k] - Z[k], F(-(k + 1))) for k in range(3)]
        upper = [(F(0), F(1))] + [(Pm[k] + Z[k], F(-(k + 1))) for k in range(3)]
        ok, S, wdt = window_exists(lower, upper, sigma)
        if not ok:
            return False, None
        worst = wdt if worst is None else min(worst, wdt)
    return True, worst


def nurp(b):
    """Theorem 2.4 with H = 1; b = [b1, b2, b3, b4] keys (nonincreasing tilts)."""
    Hh = ONE
    R = V - 4 * Hh
    ws = [whi(k) for k in b]
    assert all(ws[i] >= ws[i + 1] for i in range(3))
    wd = W_DELTA_HI
    a = rdn(1 / wd)
    beta = [rdn(1 / w) for w in ws]
    if not (2 + a + beta[0] + beta[1] > V):
        return False, None
    SA = rdn(ellH(Hh, wd))
    EA = max(F(0), rup(eH(Hh, wd)))
    worst = None
    any_case = False
    for X in range(4):
        rest = [i for i in range(4) if i != X]
        if 2 + sum(beta[i] for i in rest) > V:       # inadmissible interior triple
            continue
        any_case = True
        smax = min(ONE, SA, rdn(ellH(R, ws[X])))
        E = max(EA, rup(eH(R, ws[X])), F(0))
        for pi in itertools.permutations(rest):
            Bs = [beta[i] for i in pi]
            Z = [rdn(ellH(Hh, ws[pi[0]]) / 2), rdn(ellH(Hh, ws[pi[1]]) / 2), rdn(ellH(R, ws[pi[2]]) / 2)]
            Pm, Pp = pins(Bs)
            lower = [(V - 1 + E, F(-3))] + [(Pp[k] - Z[k], F(-(k + 1))) for k in range(3)]
            upper = [(F(0), F(1))] + [(Pm[k] + Z[k], F(-(k + 1))) for k in range(3)]
            ok, S, wdt = window_exists(lower, upper, smax)
            if not ok:
                return False, None
            worst = wdt if worst is None else min(worst, wdt)
    return True, worst if any_case else None


def t16_g(tau):
    tau = F(tau)
    thi = rad_hi(tau)
    sp = min(rdn(ellH(1, whi(str(tau)))), SCORE)
    dp = V - 4 * sp
    io = (1 - sp) / 2
    sig = 1 - dp * thi
    hyp = (V / 5 < sp <= SCORE and (1 - dp) / thi > sp + dp and sig > 0 and V - 2 * sp - 2 * io < 3 * sig)
    g = max(V - sp - io - 3 * sig, V - 2 * sp - 2 * io - 2 * sig)
    return hyp, g


def main():
    tab = json.load(open(os.path.join(PROD, "c13_tables.json")))
    step = F(1, 100)
    report = {}

    def nxt(x):
        return str(F(x) + step)

    # FC1
    n = 0
    for r in tab["FC1"]:
        x, T = r["t2_max"], r["t1_excluded_up_to"]
        if T is None:
            assert not fc1(x, x, x)
            continue
        assert fc1(str(F(T)), x, x) and not fc1(nxt(T), x, x)
        n += 1
    report["FC1_rows"] = n
    # T16 / M1+
    hyp, g = t16_g("1.28")
    assert hyp and g < SQRT2_LO - GAMMA
    hyp2, g2 = t16_g("1.29")
    assert not (hyp2 and g2 < SQRT2_LO - GAMMA)
    n = 0
    for r in tab["T16"][1:]:
        tau, T = r["tau"], r["T16"]
        if T is None:
            continue
        hyp, g = t16_g(tau)
        assert hyp and ellH(GAMMA, whi(str(F(T)))) > g
        assert not ellH(GAMMA, whi(nxt(T))) > g
        n += 1
    report["T16_rows"] = n
    # T15NU
    n = 0
    for r in tab["T15NU"]:
        tau, t2, T = r["tau(t3<=)"], r["t2_max"], r["t1_excluded_up_to"]
        if T is None:
            continue
        assert t15nu(tau, str(F(T)), t2), r
        assert not t15nu(tau, nxt(T), t2), r
        n += 1
    report["T15NU_rows"] = n
    # NUFF1 (R-C: delta = tau degrees) and NUFF1_RB (delta = 1/64 rad)
    for key, lab in (("NUFF1", None), ("NUFF1_RB", "delta")):
        n = 0
        for r in tab[key]:
            dl = lab or r["delta"]
            b2, b3, T = r["t2_max"], r["t3_max"], r["t1_excluded_up_to"]
            ok, wmin = nuff1(dl, [str(F(T)), b2, b3])
            assert ok, r
            assert not nuff1(dl, [nxt(T), b2, b3])[0], r
            n += 1
        report[key + "_rows"] = n
    # NURP
    n = 0
    for r in tab["NURP"]:
        b2, b3, b4, T = r["t2_max"], r["t3_max"], r["t4_max"], r["t1_excluded_up_to"]
        ok, wmin = nurp([str(F(T)), b2, b3, b4])
        assert ok, r
        assert not nurp([nxt(T), b2, b3, b4])[0], r
        n += 1
    report["NURP_rows"] = n
    # controls: RP4 F1 corner and FF1 threshold
    ok, w828 = nurp(["8.28"] * 4)
    assert ok
    assert not nurp(["8.29"] * 4)[0]
    assert nuff1("delta", ["8.03"] * 3)[0] and not nuff1("delta", ["8.04"] * 3)[0]
    report["NURP_8.28^4_min_width_at_FM_midpoint"] = float(w828)
    # rows certified purely by pruning (every interior triple inadmissible): FC1 content only
    pure = [r for r in tab["NURP"] if r["min_window_width"] == "None"]
    for r in pure:
        assert fc1(str(F(r["t1_excluded_up_to"])), r["t2_max"], r["t3_max"])
    report["NURP_rows_that_are_pure_FC1"] = len(pure)
    json.dump(report, open(os.path.join(HERE, "xa_tables.json"), "w"), indent=1)
    print(report)
    print("XA_TABLES PASS")


if __name__ == "__main__":
    main()
