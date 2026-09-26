"""a5-adversarial-review: own float model of E1 and of genuine 17-square packings.

Written from scratch by a5 (no code imported from other agents). E1 data are read from
phase1/shared/e1_exact.json (K-elements evaluated at t0 with mpmath, 50 digits, then rounded to float64).
Conventions (as in local_e1.tex Sec. 1): Q(a,th) = {a + p u + q v : |p|,|q| <= 1/2}, u=(cos,sin), v=(-sin,cos);
P_k = a + (e1 u + e2 v)/2 with (e1,e2) = (+,+),(-,+),(-,-),(+,-); edge normals n_0=u, n_1=v, n_2=-u, n_3=-v.
Status of everything computed with this module: FLOAT.
"""
import json
import os
from fractions import Fraction

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E1_PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
NONCORE = [2, 4, 9, 13]
EPS = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], dtype=float) / 2.0  # vertex offsets in (u,v)
N0 = np.array([(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)])  # edge normals in the (u,v) frame

mp.mp.dps = 50


def _load():
    d = json.load(open(E1_PATH))
    lo, hi = (Fraction(s) for s in d["t0_isolating_interval"])
    coeffs = [int(c) for c in d["P_t_desc"]]

    def P(t):
        v = mp.mpf(0)
        for c in coeffs:
            v = v * t + c
        return v

    t0 = mp.findroot(P, (mp.mpf(lo.numerator) / lo.denominator, mp.mpf(hi.numerator) / hi.denominator),
                     solver="anderson")

    def ev(lst):
        v = mp.mpf(0)
        for c in reversed(lst):
            f = Fraction(c)
            v = v * t0 + mp.mpf(f.numerator) / f.denominator
        return v

    X = np.zeros((17, 3))
    for s in d["squares"]:
        i = s["i"]
        x, y, c, sn = ev(s["x"]), ev(s["y"]), ev(s["cos"]), ev(s["sin"])
        th = mp.atan2(sn, c)
        X[i] = [float(x), float(y), float(th)]
    U = float(mp.mpf(Fraction(d["U_isolating_interval"][0]).numerator) /
              Fraction(d["U_isolating_interval"][0]).denominator)
    return X, U, float(t0)


E1, U, T0 = _load()
# signed E1 angles as used by the chart: squares 0,3,4,5,8,13 at +theta_B (50.195 deg), 7 at +36.62 deg.
THB = 2 * np.arctan(T0)


def rot(th):
    c, s = np.cos(th), np.sin(th)
    return np.array([[c, -s], [s, c]])


def verts(X, i):
    a = X[i, :2]
    R = rot(X[i, 2])
    return a + EPS @ R.T  # 4x2


def normal(X, i, m):
    return rot(X[i, 2]) @ N0[m]


def w_of(phi):
    return 0.5 * (abs(np.cos(phi)) + abs(np.sin(phi)))


def G_line(X, o, m, q):
    """support-form separation value of line (o,m) against square q (>=0 iff the line separates)."""
    n = normal(X, o, m)
    return n @ (X[q, :2] - X[o, :2]) - 0.5 - w_of(X[q, 2] - X[o, 2])


def pair_best(X, i, j):
    best = (-1e9, None)
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            g = G_line(X, o, m, q)
            if g > best[0]:
                best = (g, (o, m, q))
    return best


def check_packing(X, L, tol=1e-12):
    """returns (ok, worst pair value, worst wall value)."""
    worst_pair = 1e9
    for i in range(17):
        for j in range(i + 1, 17):
            if np.linalg.norm(X[i, :2] - X[j, :2]) > 1.5 + 1e-9:
                continue  # centres > 1.5 apart: circumscribed discs radius sqrt(2)/2 -> disjoint
            g, _ = pair_best(X, i, j)
            worst_pair = min(worst_pair, g)
    worst_wall = 1e9
    for i in range(17):
        V = verts(X, i)
        worst_wall = min(worst_wall, V.min(), (L - V).min())
    return (worst_pair >= -tol and worst_wall >= -tol), worst_pair, worst_wall


def angdiff(a, b):
    """|a-b| mod pi/2 (signed representative in (-pi/4, pi/4])."""
    d = (a - b + np.pi / 4) % (np.pi / 2) - np.pi / 4
    return d


def chart_z(X):
    """core deviation vector (x,y,phi) for identity labelling, angles mod pi/2."""
    z = []
    for i in CORE:
        z += [X[i, 0] - E1[i, 0], X[i, 1] - E1[i, 1], angdiff(X[i, 2], E1[i, 2])]
    return np.array(z)


# ---- chart B' special rows (own formulas from local_e1.tex Sec 4-5) ----
def strut_S4(X):
    a8, th8 = X[8, :2], X[8, 2]
    v8 = np.array([-np.sin(th8), np.cos(th8)])
    P = verts(X, 16)[1]
    return (-v8) @ (P - a8) - 1.5


def strut_S13(X):
    a3, th3 = X[3, :2], X[3, 2]
    v3 = np.array([-np.sin(th3), np.cos(th3)])
    P = verts(X, 12)[1]
    return (-v3) @ (P - a3) - 1.5


def shelfmid(X):
    return X[6, 1] - 0.5 * np.cos(X[6, 2]) - 1.0


def strut_hyp(X, S, H, K):
    """STRUT hypothesis slack mu - tan(|phi|/2) with mu = 1/2 - |beta|; also f, h."""
    phi = angdiff(X[S, 2], X[H, 2])
    thS = X[H, 2] + phi
    uS = np.array([np.cos(thS), np.sin(thS)])
    P = verts(X, K)[1]
    beta = uS @ (P - X[S, :2])
    return 0.5 - abs(beta) - np.tan(abs(phi) / 2), phi, beta


def shelf_hyp(X):
    phi2 = angdiff(X[2, 2], 0.0)
    th6 = X[6, 2]
    M6 = X[6, :2] - 0.5 * np.array([-np.sin(th6), np.cos(th6)])
    return 0.5 * (np.cos(phi2) - abs(np.sin(phi2))) - abs(M6[0] - X[2, 0]), phi2


if __name__ == "__main__":
    ok, wp, ww = check_packing(E1, U)
    print("U =", repr(U), "t0 =", T0, "theta_B deg =", np.degrees(THB))
    print("E1 genuine packing:", ok, "worst pair", wp, "worst wall", ww)
    print("E1 angles deg:", np.round(np.degrees(E1[:, 2]), 6))
    print("S4, S13, shelfmid at E1:", strut_S4(E1), strut_S13(E1), shelfmid(E1))
    print("strut hyp 4:", strut_hyp(E1, 4, 8, 16), "13:", strut_hyp(E1, 13, 3, 12), "shelf:", shelf_hyp(E1))
    # contact pairs at E1
    cp = []
    for i in range(17):
        for j in range(i + 1, 17):
            g, line = pair_best(E1, i, j)
            if abs(g) < 1e-9:
                cp.append((i, j))
    print("contact pairs (support form, |G|<1e-9):", len(cp), cp)
