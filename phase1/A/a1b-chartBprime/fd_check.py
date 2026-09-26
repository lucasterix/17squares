"""Finite-difference validation (mpmath, 50 digits) of the exact row gradients AND Hessians of chart B' (adapted from A1):
rows are re-evaluated from perturbed poses (x_i, y_i, theta_i^{E1} + phi_i) with cos/sin of the perturbed
angle, i.e. independently of the J-rotation formulas used in row_grad.  FLOAT-level sanity check."""
import mpmath as mp, sys
from kfield import *
from chart import *
mp.mp.dps = 50
BASE = {}
for i in range(N):
    X, Y, C, S = SQ[i]
    BASE[i] = [mp.mpf(enclose(X).mid().str(60, radius=False)), mp.mpf(enclose(Y).mid().str(60, radius=False)),
               mp.atan2(mp.mpf(enclose(S).mid().str(60, radius=False)), mp.mpf(enclose(C).mid().str(60, radius=False)))]
Umf = mp.mpf(enclose(L).mid().str(60, radius=False))
EKm = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def pose(i, pert):
    x, y, a = BASE[i]
    return x + pert.get((i, "x"), 0), y + pert.get((i, "y"), 0), a + pert.get((i, "t"), 0)


def V(i, k, pert):
    x, y, a = pose(i, pert); e1, e2 = EKm[k]
    return x + (e1 * mp.cos(a) - e2 * mp.sin(a)) / 2, y + (e1 * mp.sin(a) + e2 * mp.cos(a)) / 2


def Nm(i, m, pert):
    a = pose(i, pert)[2] + m * mp.pi / 2
    return mp.cos(a), mp.sin(a)


def val(spec, pert, dL=0):
    t = spec[0]
    if t == "wall":
        _, i, k, w = spec; P = V(i, k, pert); Ls = Umf + dL
        return {"x>=0": P[0], "y>=0": P[1], "x<=L": Ls - P[0], "y<=L": Ls - P[1]}[w]
    if t in ("pair", "strut"):
        _, o, m, q, k = spec; n = Nm(o, m, pert); P = V(q, k, pert); x, y, _ = pose(o, pert)
        return n[0] * (P[0] - x) + n[1] * (P[1] - y) - (mp.mpf(1) / 2 if t == "pair" else mp.mpf(3) / 2)
    if t == "shelf":
        return V(spec[1], spec[2], pert)[1] - 1
    if t == "shelfmid":                       # midpoint of edge 3 of square 6: a_6 - v_6/2, y = y_6 - cos(th_6)/2
        x, y, a = pose(spec[1], pert)
        return y - mp.cos(a) / 2 - 1


worst = 0; worst_v0 = 0; nrows = 0; worst_h = 0
from hessian_distinct import row_hess
specs = set()
for name in ("Bp",):
    ch = chart_def(name)
    for sel, rows in selections(ch):
        specs.update(rows)
h = mp.mpf(10) ** -20
for spec in sorted(specs, key=str):
    nrows += 1
    worst_v0 = max(worst_v0, abs(val(spec, {})))
    g, dL = row_grad(spec)
    for i in range(N):
        for c_ in "xyt":
            fd = (val(spec, {(i, c_): h}) - val(spec, {(i, c_): -h})) / (2 * h)
            ex = fl(g[(i, c_)]) if (i, c_) in g else 0.0
            worst = max(worst, abs(fd - ex))
    fdL = (val(spec, {}, h) - val(spec, {}, -h)) / (2 * h)
    worst = max(worst, abs(fdL - dL))
    # Hessian by second differences
    Hx = row_hess(spec)
    touched = sorted({kk for kk in g} | {a for pr in Hx for a in pr})
    h2 = mp.mpf(10) ** -12
    for a in touched:
        for b in touched:
            if b < a:
                continue
            def pv(sa, sb):
                p = {}
                p[a] = p.get(a, 0) + sa * h2
                p[b] = p.get(b, 0) + sb * h2
                return val(spec, p)
            fd2 = (pv(1, 1) - pv(1, -1) - pv(-1, 1) + pv(-1, -1)) / (4 * h2 * h2)
            key = tuple(sorted([a, b]))
            ex = fl(Hx[key]) if key in Hx else 0.0
            worst_h = max(worst_h, abs(fd2 - ex))
print("rows checked", nrows, "max |g(E1)| (float) %.2e" % float(worst_v0), "max |FD - exact gradient| %.2e" % float(worst),
      "max |FD2 - exact Hessian| %.2e" % float(worst_h))
sys.exit(0 if worst < 1e-12 and worst_v0 < 1e-40 and worst_h < 1e-10 else 1)
