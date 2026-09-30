"""FLOAT geometry helpers for SEMI-Burns (never used for bounds).
Square i: centre (x,y), angle th; vertices x + R(th)(+-1/2,+-1/2).
Option (i,j,p,k): p=0 -> face k of square i separates (normal n=(cos(th_i+k pi/2), sin(th_i+k pi/2))),
                  p=1 -> face k of square j separates (normal of j, pointing from j to i).
margin(option) = min over vertices v of the other square of n.(v - c_owner) - 1/2  (>= 0 iff separated by that face)."""
import json, math
import numpy as np
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604551
T = 4675530093604551 / 10**15
CORN = np.array([[.5, .5], [-.5, .5], [-.5, -.5], [.5, -.5]])


def verts(x, y, th):
    c, s = math.cos(th), math.sin(th)
    R = np.array([[c, -s], [s, c]])
    return np.array([x, y]) + CORN @ R.T


def normal(th, k):
    a = th + k * math.pi / 2
    return np.array([math.cos(a), math.sin(a)])


def opt_margin(P, i, j, p, k):
    (xi, yi, ti), (xj, yj, tj) = P[i], P[j]
    if p == 0:
        n = normal(ti, k); V = verts(xj, yj, tj); c = np.array([xi, yi])
    else:
        n = normal(tj, k); V = verts(xi, yi, ti); c = np.array([xj, yj])
    return float(np.min((V - c) @ n)) - 0.5


def best_options(P, i, j):
    m = sorted(((opt_margin(P, i, j, p, k), p, k) for p in (0, 1) for k in range(4)), reverse=True)
    return m


def wall_margins(P, L):
    out = []
    for i, (x, y, th) in enumerate(P):
        V = verts(x, y, th)
        out.append((V[:, 0].min(), L - V[:, 0].max(), V[:, 1].min(), L - V[:, 1].max()))
    return out


def load_basin_burns(k=0):
    B = json.load(open(ROOT + '/work/probe-structure/basins_all.json'))
    hits = [b for b in B if abs(b['L'] - 4.677648294965133) < 5e-7]
    b = hits[k]
    return [tuple(v) for v in b['sq']], b['L']


def contacts(P, L, tol=1e-3):
    n = len(P); pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            m = best_options(P, i, j)
            if m[0][0] < tol:
                pairs.append((i, j, [(round(a, 7), p, k) for a, p, k in m if a < tol]))
    walls = [(i, w, round(v, 7)) for i, wm in enumerate(wall_margins(P, L)) for w, v in enumerate(wm) if v < tol]
    return pairs, walls


def load_f2():
    """Burns F2 exact reference (S4 labels; sb1's chart reference). Returns float (x,y,th) list and float L."""
    from fractions import Fraction as Fr
    d = json.load(open(ROOT + '/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'))
    P = []
    for s in d['squares']:
        P.append((float(Fr(s['x'])), float(Fr(s['y'])), math.atan2(float(Fr(s['sin'])), float(Fr(s['cos'])))))
    return P, float(Fr(d['L']))
