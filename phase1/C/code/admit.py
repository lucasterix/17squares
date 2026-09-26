"""Exact admission path for a float configuration (rule 8).

admit(X, n): dilate positions by (1+eta) about the container centre (opens all contacts), rationalise
  every orientation through tau = tan(t'/2) in Q  (t' = t reduced mod pi/2 into (-pi/4,pi/4]; this is an
  exact symmetry of the unit square itself, NOT a fold of the configuration), so that
  cos = (1-tau^2)/(1+tau^2), sin = 2tau/(1+tau^2) are exact rationals with cos^2+sin^2 = 1;
  rationalise the centres (denominator 10^12); compute all vertices exactly (Fractions); translate so the
  exact bounding box starts at (0,0); side L_exact = max(width, height).
  Exact separating-axis test: every pair must have one of its 4 edge normals on which the projections
  of the two closed squares overlap in at most one point (touching allowed).  Pairs whose exact centre
  distance^2 >= 2 are separated (circumradius sqrt2/2) without further test.
  Returns (L_exact: Fraction, certificate dict) for the first eta that passes, else (None, info).
compare_U(L_exact): exact comparison with the isolating interval of U taken from the repo's exact data
  (SOLUTION_20260922_2045.tex line 315, 60 digits): U_LO = 4.675530093604550951634111270483146648767, U_HI = U_LO + 1e-39.
"""
from fractions import Fraction as F
import math
import numpy as np

U_LO = F(4675530093604550951634111270483146648767, 10 ** 39)
U_HI = U_LO + F(1, 10 ** 39)


def _rat_pose(x, y, t, den_t=10 ** 9, den_c=10 ** 12):
    tr = math.remainder(t, math.pi / 2)  # in [-pi/4, pi/4]
    tau = F(math.tan(tr / 2)).limit_denominator(den_t)
    c = (1 - tau * tau) / (1 + tau * tau)
    s = 2 * tau / (1 + tau * tau)
    return F(round(x * den_c), den_c), F(round(y * den_c), den_c), c, s, tau


def _verts(cx, cy, c, s):
    h = F(1, 2)
    out = []
    for e, d in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((cx + h * (e * c - d * s), cy + h * (e * s + d * c)))
    return out


def exact_check(poses):
    """poses: list of (cx, cy, c, s) Fractions.  returns (ok, L_exact, bad_pairs, shifted vertices)."""
    V = [_verts(*p[:4]) for p in poses]
    mnx = min(v[0] for vs in V for v in vs)
    mny = min(v[1] for vs in V for v in vs)
    V = [[(v[0] - mnx, v[1] - mny) for v in vs] for vs in V]
    W = max(v[0] for vs in V for v in vs)
    H = max(v[1] for vs in V for v in vs)
    L = max(W, H)
    n = len(poses)
    bad = []
    for i in range(n):
        for j in range(i + 1, n):
            dx = poses[j][0] - poses[i][0]
            dy = poses[j][1] - poses[i][1]
            if dx * dx + dy * dy >= 2:
                continue
            sep = False
            for (c, s) in ((poses[i][2], poses[i][3]), (poses[j][2], poses[j][3])):
                for ax in ((c, s), (-s, c)):
                    pi_ = [ax[0] * v[0] + ax[1] * v[1] for v in V[i]]
                    pj_ = [ax[0] * v[0] + ax[1] * v[1] for v in V[j]]
                    if max(pi_) <= min(pj_) or max(pj_) <= min(pi_):
                        sep = True
                        break
                if sep:
                    break
            if not sep:
                bad.append((i, j))
    return len(bad) == 0, L, bad, V


def admit(X, n, etas=(1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5)):
    X = np.asarray(X, float)
    t = X[2 * n:3 * n]
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    x0 = X[:n] - (X[:n] - h).min()
    y0 = X[n:2 * n] - (X[n:2 * n] - h).min()
    Lf = max((x0 + h).max(), (y0 + h).max())
    last = None
    for eta in etas:
        f = 1.0 + eta
        xs = (x0 - Lf / 2) * f + Lf * f / 2
        ys = (y0 - Lf / 2) * f + Lf * f / 2
        poses = [_rat_pose(xs[i], ys[i], t[i]) for i in range(n)]
        ok, L, bad, V = exact_check(poses)
        last = dict(eta=eta, ok=ok, bad=bad, L=L)
        if ok:
            cert = dict(eta=eta, L_exact=str(L), L_float=float(L),
                        poses=[dict(cx=str(p[0]), cy=str(p[1]), tau=str(p[4])) for p in poses])
            return L, cert
    return None, dict(eta=last['eta'], bad=last['bad'], L_float=float(last['L']))


def compare_U(L):
    if L is None:
        return 'not-admitted'
    if L < U_LO:
        return 'BELOW_U'
    if L > U_HI:
        return 'ABOVE_U'
    return 'INSIDE_U_INTERVAL'


def recheck_cert(cert, n):
    """independent exact re-check from the stored certificate strings, by a DIFFERENT criterion:
    exact octagon (Minkowski-sum) depth  1/2 + (|cos D|+|sin D|)/2 - max(|u_i.d|,|w_i.d|,|u_j.d|,|w_j.d|) <= 0
    for every pair (cos D, sin D from the exact rational cos/sin), and every square's axis-aligned extent
    [c - (|cos|+|sin|)/2, c + (|cos|+|sin|)/2] inside [0, L_exact] after the exact bbox shift."""
    P = []
    for p in cert['poses']:
        tau = F(p['tau'])
        c = (1 - tau * tau) / (1 + tau * tau)
        s = 2 * tau / (1 + tau * tau)
        assert c * c + s * s == 1
        P.append((F(p['cx']), F(p['cy']), c, s))
    hw = [(abs(c) + abs(s)) / 2 for (_, _, c, s) in P]
    mnx = min(P[i][0] - hw[i] for i in range(n))
    mny = min(P[i][1] - hw[i] for i in range(n))
    L = max(max(P[i][0] - mnx + hw[i] for i in range(n)), max(P[i][1] - mny + hw[i] for i in range(n)))
    ok = True
    for i in range(n):
        for j in range(i + 1, n):
            xi, yi, ci, si = P[i]
            xj, yj, cj, sj = P[j]
            dx, dy = xj - xi, yj - yi
            cD = ci * cj + si * sj
            sD = ci * sj - si * cj
            pm = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            if F(1, 2) + (abs(cD) + abs(sD)) / 2 - pm > 0:
                ok = False
    return ok and (str(L) == cert['L_exact']), L
