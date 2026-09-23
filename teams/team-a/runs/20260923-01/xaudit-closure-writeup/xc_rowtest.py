"""xc_rowtest.py -- exact random test of the extreme-vertex normal table and poke semantics used by
xc_jx_verify.py, against direct polygon geometry (own code; a consistency test, not a proof -- the proof is
the derivation in ext_normals' docstring).

For random rational Pythagorean frames (both signs, tilts in (0, pi/4]), random rational centres, each side
S in {L,R,B,T} and a random poke depth 0 < p < min(a,c):
  - the open chord of the square on the line at the poke position (x = x - w/2 + p for L, etc.) is computed by
    exact clipping of the line against the four edges;
  - its length must equal p/K;
  - for random m: (m <= lower/left chord end)  <=>  n_lo.(P_lo - z) >= 1/2   and
                  (upper/right chord end <= m + gamma)  <=>  n_hi.(P_hi - z) >= 1/2.
Expected final line: XC-ROWTEST PASS
"""
import random
from fractions import Fraction as Fr
import xc_jx_verify as X

random.seed(20260923)
G = X.GAM
BAD = []


def frame(sig, p, q):
    # Pythagorean (c, a) = ((q^2-p^2)/(q^2+p^2), 2pq/(q^2+p^2)), with a <= c
    c, a = Fr(q * q - p * p, q * q + p * p), Fr(2 * p * q, q * q + p * p)
    if a > c:
        c, a = a, c
    return c, a


def chord(z, u, v, axis, level):
    """open chord {t : point with coordinate[axis] = level, other coordinate t, lies in int Q}; exact."""
    lo, hi = None, None
    # |u.(P - z)| < 1/2 and |v.(P - z)| < 1/2, P = (level, t) if axis == 0 else (t, level)
    for n in (u, v):
        na, nt = (n[0], n[1]) if axis == 0 else (n[1], n[0])
        base = na * (level - (z[0] if axis == 0 else z[1]))
        zt = z[1] if axis == 0 else z[0]
        # -1/2 < base + nt (t - zt) < 1/2
        if nt == 0:
            if not (-Fr(1, 2) < base < Fr(1, 2)):
                return None
            continue
        t1 = zt + (-Fr(1, 2) - base) / nt
        t2 = zt + (Fr(1, 2) - base) / nt
        a, b = min(t1, t2), max(t1, t2)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if lo is None or lo >= hi:
        return None
    return lo, hi


n_tests = 0
for trial in range(1500):
    sig = random.choice((1, -1))
    p, q = random.randint(1, 40), random.randint(41, 90)
    c, a = frame(sig, p, q)
    S = sig * a
    u, v = (c, S), (-S, c)
    z = (Fr(random.randint(1000, 3600), 1000), Fr(random.randint(1000, 3600), 1000))
    w, K = c + a, a * c
    m = a / (1 + c)
    T = X.tilt(sig, m, m)
    assert T["c"] == (c, c) and T["a"] == (a, a)
    for side in "LRBT":
        pk = Fr(random.randint(1, 999), 1000) * min(a, c)
        axis = X.AX[side]
        e = X.EOUT[side]
        level = z[axis] + e * (w / 2 - pk)          # line at poke depth pk inside the extreme vertex
        ch = chord(z, u, v, axis, level)
        if ch is None or ch[1] - ch[0] != pk / K:
            BAD.append(("chord length", sig, side))
            continue
        nlo, nhi = X.ext_normals(T, side)
        nlo = (nlo[0][0], nlo[1][0])
        nhi = (nhi[0][0], nhi[1][0])
        for _ in range(6):
            mv = ch[0] + Fr(random.randint(-500, 500), 10000)
            P = (level, mv) if axis == 0 else (mv, level)
            lhs = nlo[0] * (P[0] - z[0]) + nlo[1] * (P[1] - z[1]) >= Fr(1, 2)
            if lhs != (mv <= ch[0]):
                BAD.append(("lo", sig, side))
            mh = ch[1] - G + Fr(random.randint(-500, 500), 10000)
            P = (level, mh + G) if axis == 0 else (mh + G, level)
            rhs = nhi[0] * (P[0] - z[0]) + nhi[1] * (P[1] - z[1]) >= Fr(1, 2)
            if rhs != (ch[1] <= mh + G):
                BAD.append(("hi", sig, side))
            n_tests += 2
print("tests", n_tests, "failures", len(BAD), BAD[:5])
print("XC-ROWTEST PASS" if not BAD else "XC-ROWTEST FAIL")
