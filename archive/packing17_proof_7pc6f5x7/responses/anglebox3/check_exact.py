#!/usr/bin/env python
"""
INDEPENDENT CHECKER for the generalised cell lemma certificates.

Shares no code and no library with the generator: no arb, no mpmath, no numpy,
no float anywhere in the verification path.  Everything is Fraction arithmetic
with self-certified alternating-series brackets.

  * pi is bracketed by Machin's formula pi/4 = 4 atan(1/5) - atan(1/239) using
    the alternating-series bracket (consecutive partial sums straddle the sum).
  * cos, sin at a rational argument in [0,1] likewise by alternating Taylor
    brackets (terms decrease for |x| <= 1).
  * the monotonicity facts used are proved in the header of cell_lemma.py:
    w(t) = |cos t| + |sin t| is even, pi/2-periodic, w >= 1 with w(0)=1, and
    w is strictly increasing on [0, 45 deg] since w'(t) = cos t - sin t > 0.

For every certificate it verifies, for every pair i<j:
    A_ij  >=  max_{t in J_i u J_j} w(t)       (upper bound really is one)
    V_ij  <=  min_{phi in [ai-bj, bi-aj]} w(phi)
    p_ij  ==  (1 + V_ij) / (2 A_ij)           (exact rational identity)
and then  pstar == min_ij p_ij,  c == 1 + k*pstar,  and reports c vs U.
Exit code 0 only if every check passes; nonzero otherwise.  The word
"VERIFIED" is never printed unless every assertion passed -- callers must use
the EXIT CODE, not substring matching.
"""

import json
import sys
from fractions import Fraction as F

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
    return cond


# ---------------------------------------------------------------- series ---
GRID = 10 ** 40           # all brackets are widened outward to multiples of 1/GRID


def coarsen(lo, hi):
    """Widen [lo,hi] outward to multiples of 1/GRID.  Keeps denominators small
    so that exact rational powers stay cheap; always a superset."""
    return (F((lo * GRID).__floor__() - 1, GRID),
            F(-((-hi * GRID).__floor__()) + 1, GRID))


def atan_bracket(x, n=80):
    """(lo,hi) enclosing atan(x) for 0 < x < 1; alternating series with
    strictly decreasing terms, so consecutive partial sums straddle the sum."""
    s, partial = F(0), []
    for k in range(n + 2):
        s += F((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
        partial.append(s)
    a, b = partial[-2], partial[-1]
    return coarsen(min(a, b), max(a, b))


def pi_bracket():
    a_lo, a_hi = atan_bracket(F(1, 5), 70)
    b_lo, b_hi = atan_bracket(F(1, 239), 25)
    return coarsen(4 * (4 * a_lo - b_hi), 4 * (4 * a_hi - b_lo))


PI_LO, PI_HI = pi_bracket()


def cos_bracket(x, n=18):
    """(lo,hi) enclosing cos(x) for 0 <= x <= 1."""
    assert 0 <= x <= 1
    s, partial = F(0), []
    for k in range(n + 2):
        s += F((-1) ** k) * x ** (2 * k) / _fact(2 * k)
        partial.append(s)
    a, b = partial[-2], partial[-1]
    return coarsen(min(a, b), max(a, b))


def sin_bracket(x, n=18):
    assert 0 <= x <= 1
    s, partial = F(0), []
    for k in range(n + 2):
        s += F((-1) ** k) * x ** (2 * k + 1) / _fact(2 * k + 1)
        partial.append(s)
    a, b = partial[-2], partial[-1]
    return coarsen(min(a, b), max(a, b))


_FCACHE = {0: 1}


def _fact(m):
    if m not in _FCACHE:
        _FCACHE[m] = _fact(m - 1) * m
    return _FCACHE[m]


def rad_bracket(deg):
    """(lo,hi) enclosing deg*pi/180 for deg >= 0."""
    d = F(deg)
    assert d >= 0
    return coarsen(d * PI_LO / 180, d * PI_HI / 180)


_WCACHE = {}


def w_bracket(deg):
    """(lo,hi) enclosing w(t) = cos t + sin t at t = deg degrees, 0 <= deg <= 45."""
    d = F(deg)
    if d in _WCACHE:
        return _WCACHE[d]
    assert 0 <= d <= 45
    x_lo, x_hi = rad_bracket(d)
    x_lo = max(x_lo, F(0))                # true argument is >= 0; clamping only widens
    assert x_hi <= 1                      # keeps the Taylor brackets valid
    # cos decreasing, sin increasing on [0, pi/2]
    c_lo = cos_bracket(x_hi)[0]
    c_hi = cos_bracket(x_lo)[1]
    s_lo = sin_bracket(x_lo)[0]
    s_hi = sin_bracket(x_hi)[1]
    _WCACHE[d] = (c_lo + s_lo, c_hi + s_hi)
    return _WCACHE[d]


# ------------------------------------------------------------ the checks ---
U = F(4675530093604550951634111270483146648767, 10 ** 39)
LB = F(45625, 10000)


def sup_w_true_upper(lo, hi):
    """Upper bound for max_{t in [lo,hi]} w(t), lo,hi in degrees, |.| <= 45."""
    m = max(abs(F(lo)), abs(F(hi)))
    return w_bracket(m)[1]


def inf_w_true_lower(lo, hi):
    """Lower bound for min_{phi in [lo,hi]} w(phi).

    SOUNDNESS GUARD.  w is pi/2-periodic, so the "minimum at the endpoint of
    smaller |phi|" shortcut is valid ONLY while the whole difference interval
    stays inside [-45,45] degrees; beyond 45 deg w turns back down towards
    w(90)=1 and the shortcut would return a lower bound that is NOT one.
    Refuse instead of guessing."""
    if not (-45 <= F(lo) <= F(hi) <= 45):
        check(False, f"difference interval [{lo},{hi}] leaves [-45,45] deg: "
                     f"the monotonicity shortcut for inf w is NOT valid there")
        return F(1)                      # w >= 1 always: safe fallback
    if F(lo) <= 0 <= F(hi):
        return F(1)
    m = min(abs(F(lo)), abs(F(hi)))
    return w_bracket(m)[0]


def verify(cert):
    name = cert["name"]
    n, k = cert["n"], cert["k"]
    box = [(F(a), F(b)) for a, b in cert["box"]]
    check(len(box) == n, f"{name}: box length")
    check(k * k < n, f"{name}: pigeonhole needs k^2 < n, got k={k}, n={n}")
    degen_ok = cert.get("degenerate_ok", False)
    for a, b in box:
        check(a < b or degen_ok,
              f"{name}: box has a coordinate of ZERO width: [{a},{b}]")
        check(-45 <= a <= b <= 45, f"{name}: angle outside [-45,45]")

    seen = set()
    pstar = None
    for rec in cert["pairs"]:
        i, j = rec["i"], rec["j"]
        seen.add((i, j))
        A = F(*rec["A"])
        V = F(*rec["V"])
        p = F(*rec["p"])
        ai, bi = box[i]
        aj, bj = box[j]
        # A must be a genuine upper bound for sup w over J_i and over J_j
        Atrue = max(sup_w_true_upper(ai, bi), sup_w_true_upper(aj, bj))
        check(A >= Atrue, f"{name}: pair({i},{j}) A={float(A)} < true sup w {float(Atrue)}")
        # V must be a genuine lower bound for inf w(t_i - t_j)
        Vtrue = inf_w_true_lower(ai - bj, bi - aj)
        check(V <= Vtrue, f"{name}: pair({i},{j}) V={float(V)} > true inf w {float(Vtrue)}")
        check(A > 0, f"{name}: pair({i},{j}) A must be positive")
        check(p == (1 + V) / (2 * A), f"{name}: pair({i},{j}) p arithmetic")
        if pstar is None or p < pstar:
            pstar = p
    want = {(i, j) for i in range(n) for j in range(i + 1, n)}
    check(seen == want,
          f"{name}: pair coverage incomplete: {len(seen)}/{len(want)} pairs present")
    check(pstar == F(*cert["pstar"]), f"{name}: pstar is not the minimum over pairs")
    c = F(*cert["c"])
    check(c == 1 + k * pstar, f"{name}: c != 1 + k*pstar")
    return c, len(seen), len(want)


def main(path):
    certs = json.load(open(path))
    print(f"independent exact-rational checker, pi bracketed to width "
          f"{float(PI_HI - PI_LO):.3e}")
    print(f"{'certificate':<40s} {'pairs':>9s}  {'c(B)':>14s}   verdict")
    results = {}
    for key, cert in certs.items():
        before = len(FAILS)
        c, done, total = verify(cert)
        ok = len(FAILS) == before
        verdict = ("EXCLUDES  (c > U)" if c > U else
                   "bound only, > baseline" if c > LB else
                   "bound only, <= baseline")
        if not ok:
            verdict = "CHECK FAILED"
        print(f"{cert['name']:<40s} {done:>4d}/{total:<4d}  {float(c):>14.9f}   {verdict}")
        results[key] = (float(c), ok, done == total)
    print()
    if FAILS:
        print("FAILURES:")
        for f in FAILS:
            print("  -", f)
        return 1
    print("all certificates re-verified in exact rational arithmetic; "
          "coverage done == total on every one")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "certificates.json"))
