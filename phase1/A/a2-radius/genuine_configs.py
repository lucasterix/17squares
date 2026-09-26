"""PRODUCER of explicit test configurations for the negative controls of check_a2.py (FLOAT construction; the
checker certifies feasibility itself with interval arithmetic, nothing here is trusted).

 (G1) scaled E1: all 17 squares scaled about the origin by (1+s), container (1+s)U.  A GENUINE packing (a positive
      homothety of the centres with fixed orientations keeps interior-disjoint squares interior-disjoint and inside
      the scaled container); in chart coordinates z = s (x_i, y_i, 0), dL = s U.
 (G2) near-optimal first-order motions of B': z = t v* + s w, dL = t dL* + s U (+ tiny), v* = LP-optimal first-order
      motion on the weakest face th7+ (dL* = c |v*|), w = scaling direction, s = smallest value (bisection, 50-digit
      mpmath) making all 47 rows of the branch >= 0, times 1.25.  dL/|z| -> c_B' as t -> 0.
 (G3) relaxed chart (a row removed, e.g. strut S4): a first-order SHRINKING motion (dL* < 0) exists there
      (nonzero cone, a1b); z = t v* + s w with dL < 0: a configuration of the relaxed chart at side < U.
 (G4) E1 scaled to side U - 1e-9 (expect_feasible = False): NOT chart-feasible (pair rows < 0).
Output genuine_configs.json.
"""
import json, sys
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
import mpmath
from mpmath import mp, mpf
from a2common import *

mp.dps = 50


def a2m(v):
    m, e = v.mid().man_exp()
    return mpf(int(m)) * mpf(2) ** int(e)


def e1f(i):
    x, y, c, s = e1_arb(i)
    return tuple(a2m(v) for v in (x, y, c, s))


E1F = {i: e1f(i) for i in ch["squares"]}
UF = a2m(enclose(KF.L))
EKS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def pose(i, z):
    x0, y0, c0, s0 = E1F[i]
    dx = z.get(VIDX[(i, "x")], 0); dy = z.get(VIDX[(i, "y")], 0); ph = z.get(VIDX[(i, "t")], 0)
    c = c0 * mpmath.cos(ph) - s0 * mpmath.sin(ph)
    s = s0 * mpmath.cos(ph) + c0 * mpmath.sin(ph)
    return x0 + dx, y0 + dy, c, s


def rowval(sid, z, dL):
    sp_ = SPEC[sid]
    t = sp_[0]
    if t == "wall":
        _, i, k, w = sp_
        x, y, c, s = pose(i, z); e1, e2 = EKS[k]
        px = x + (e1 * c - e2 * s) / 2; py = y + (e1 * s + e2 * c) / 2
        return {"x>=0": px, "y>=0": py, "x<=L": UF + dL - px, "y<=L": UF + dL - py}[w]
    if t == "shelfmid":
        x, y, c, s = pose(6, z)
        return y - c / 2 - 1
    _, o, m, q, k = sp_
    xo, yo, co, so = pose(o, z); xq, yq, cq, sq = pose(q, z)
    n = [(co, so), (-so, co), (-co, -so), (so, -co)][m]
    e1, e2 = EKS[k]
    px = xq + (e1 * cq - e2 * sq) / 2; py = yq + (e1 * sq + e2 * cq) / 2
    off = mpf(1) / 2 if t == "pair" else mpf(3) / 2
    return n[0] * (px - xo) + n[1] * (py - yo) - off


def Afloat(rows):
    A = np.zeros((len(rows), NV)); aL = np.zeros(len(rows))
    for p, sid in enumerate(rows):
        for k, v in GR[sid][0].items():
            A[p, k] = float(a2m(enclose(v)))
        aL[p] = GR[sid][1]
    return A, aL


def first_order_motion(rows, j=None, sg=1):
    """min dL s.t. A v + aL dL >= 0, |v|_inf <= 1 (and v_j = sg if j given)"""
    A, aL = Afloat(rows)
    m = len(rows)
    c = np.zeros(NV + 1); c[-1] = 1.0
    Aub = -np.hstack([A, aL[:, None]])
    bounds = [(-1, 1)] * NV + [(None, None)]
    if j is not None:
        bounds[j] = (sg, sg)
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(m), bounds=bounds, method="highs")
    assert res.status == 0, res.message
    return res.x[:NV], res.x[-1]


W = {}
for i in ch["squares"]:
    W[VIDX[(i, "x")]] = E1F[i][0]; W[VIDX[(i, "y")]] = E1F[i][1]


def build(rows, v, dLv, t, relax=(), extra=mpf("1.25")):
    def cfg(s):
        z = {k: mpf(t) * mpf(float(v[k])) + s * W.get(k, 0) for k in range(NV) if abs(v[k]) > 1e-15 or k in W}
        dL = mpf(t) * mpf(float(dLv)) + s * UF
        return z, dL

    def ok(s):
        z, dL = cfg(s)
        return min(rowval(sid, z, dL) for sid in rows if sid not in relax) >= 0
    lo, hi = mpf(0), mpf(t)
    while not ok(hi):
        hi *= 2
    if ok(lo):
        s = lo
    else:
        for _ in range(80):
            mid = (lo + hi) / 2
            if ok(mid):
                hi = mid
            else:
                lo = mid
        s = hi
    s = s * extra + mpf(t) ** 2 * mpf("1e-3")
    z, dL = cfg(s)
    zq = {k: Fraction(mpmath.nstr(val, 30)).limit_denominator(10 ** 22) for k, val in z.items()}
    dLq = Fraction(mpmath.nstr(dL, 30)).limit_denominator(10 ** 22)
    zq = {k: q for k, q in zq.items() if q != 0}
    vals = [rowval(sid, {k: mpf(q.numerator) / q.denominator for k, q in zq.items()},
                   mpf(dLq.numerator) / dLq.denominator) for sid in rows if sid not in relax]
    return zq, dLq, float(min(vals)), float(s)


def zjson(zq):
    return {vname(VAR[k]): fstr(q) for k, q in zq.items()}


out = dict(description=__doc__, configs=[])
rows0 = RAW[0]
# G1 scaled E1
for s in ("1/1000", "1/4000"):
    sq_ = Fraction(s)
    z = {}
    for i in ch["squares"]:
        z[VIDX[(i, "x")]] = sq_ * Fraction(mpmath.nstr(E1F[i][0], 40)).limit_denominator(10 ** 30)
        z[VIDX[(i, "y")]] = sq_ * Fraction(mpmath.nstr(E1F[i][1], 40)).limit_denominator(10 ** 30)
    # dL = s U rounded UP a little (the checker certifies all rows anyway)
    dLq = sq_ * Fraction(mpmath.nstr(UF, 40)).limit_denominator(10 ** 30) + Fraction(1, 10 ** 25)
    zinf = max(abs(q) for q in z.values())
    out["configs"].append(dict(name="G1_scaledE1_s=%s" % s, kind="genuine 17-square packing (homothety)", z=zjson(z),
                               dL=fstr(dLq), zinf=float(zinf), dL_over_z=float(dLq / zinf)))
    print(out["configs"][-1]["name"], "|z| %.3e dL %.3e ratio %.4f" % (zinf, dLq, dLq / zinf))
# G2 near-optimal motions on face th7+ (weakest face), several branches
j7 = VIDX[(7, "t")]
for bi in (0, 37, 101):
    rows = RAW[bi]
    v, dLv = first_order_motion(rows, j7, 1)
    print("branch %d: first-order optimum on face th7+: dL* = %.12f" % (bi, dLv))
    for t in ("1e-3", "2e-4", "3e-5"):
        zq, dLq, mn, s = build(rows, v, dLv, mpf(t))
        zinf = max(abs(q) for q in zq.values())
        out["configs"].append(dict(name="G2_branch%d_t=%s" % (bi, t), kind="chart-feasible near-optimal motion (face th7+)",
                                   branch_rows=rows, z=zjson(zq), dL=fstr(dLq), zinf=float(zinf),
                                   dL_over_z=float(dLq / zinf), min_row_float=mn, s=s))
        print("  t=%s: |z| %.3e dL %.3e dL/|z| %.6f (c=0.013482) min row %.2e s %.2e" % (t, zinf, dLq, dLq / zinf, mn, s))
# G3 relaxed charts: shrinking motions
for relax in (("strut:8:3:16:1",), ("strut:3:3:12:1",), ("shelfmid:6",)):
    rows = [r for r in RAW[0] if r not in relax]
    v, dLv = first_order_motion(rows)
    print("relaxed (without %s): min first-order dL = %.6f" % (relax[0], dLv))
    if dLv < -1e-9:
        t9 = mpmath.nstr(mpf("1.1e-9") / abs(mpf(float(dLv))), 6)     # side approx U - 1e-9
        for t in ("1e-3", "1e-4", t9):
            zq, dLq, mn, s = build(rows, v, dLv, mpf(t), relax=())
            zinf = max(abs(q) for q in zq.values())
            out["configs"].append(dict(name="G3_without_%s_t=%s" % (relax[0].replace(":", "_"), t),
                                       kind="feasible for the RELAXED chart, side < U", relax=list(relax),
                                       z=zjson(zq), dL=fstr(dLq), zinf=float(zinf), min_row_float=mn))
            print("  t=%s: |z| %.3e dL %.3e min row %.2e" % (t, zinf, dLq, mn))
# G4 E1 scaled to side U - 1e-9 (not feasible)
sq_ = -Fraction(1, 10 ** 9) / Fraction(mpmath.nstr(UF, 40))
z = {}
for i in ch["squares"]:
    z[VIDX[(i, "x")]] = sq_ * Fraction(mpmath.nstr(E1F[i][0], 40)).limit_denominator(10 ** 30)
    z[VIDX[(i, "y")]] = sq_ * Fraction(mpmath.nstr(E1F[i][1], 40)).limit_denominator(10 ** 30)
out["configs"].append(dict(name="G4_E1_scaled_to_side_U-1e-9", kind="NOT a packing (overlaps ~1e-9)", z=zjson(z),
                           dL=fstr(Fraction(-1, 10 ** 9)), expect_feasible=False))
json.dump(out, open("genuine_configs.json", "w"), indent=0)
print("genuine_configs.json: %d configurations, sha256 %s" % (len(out["configs"]), sha256_file("genuine_configs.json")))
