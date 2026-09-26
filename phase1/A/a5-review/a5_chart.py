"""a5-adversarial-review: own implementation of chart B' (rows re-typed from CHART_Bprime.md) and an adversarial
local search ON THE CHART (a relaxation of genuine packings), FLOAT.

Tests
  iso   : per raw branch, maximise sigma*z_j subject to all 47 rows >= 0 at d_L = 0, |z|_inf <= 1/100
          (a2 claims: only z = 0).  Reports the largest |z|_inf found.
  growth: per raw branch and target (j, sigma), fix z_j = sigma*delta, |z|_inf <= delta, minimise d_L
          (a2 claims: d_L > 0.006741*delta for delta <= 1/125, > 0.006*delta for delta <= 1/100).
  negctl: same with a row family removed (S4 / S13 / shelfmid) -> must find z != 0 at d_L <= 0 (power).
"""
import sys
import json
import time
import itertools
import numpy as np
from scipy.optimize import minimize

from a5_model import E1, U, CORE, EPS, N0, rot

WALLS = [(1, 0, 'y<=L'), (1, 1, 'x>=0'), (1, 1, 'y<=L'), (1, 2, 'x>=0'), (5, 3, 'x<=L'), (6, 1, 'x>=0'),
         (6, 2, 'x>=0'), (10, 0, 'y<=L'), (10, 1, 'y<=L'), (11, 0, 'x<=L'), (11, 2, 'y>=0'), (11, 3, 'y>=0'),
         (11, 3, 'x<=L'), (12, 2, 'y>=0'), (12, 3, 'y>=0'), (14, 0, 'x<=L'), (14, 0, 'y<=L'), (14, 1, 'y<=L'),
         (14, 3, 'x<=L'), (15, 1, 'x>=0'), (15, 2, 'x>=0'), (16, 0, 'x<=L'), (16, 3, 'x<=L')]
SINGLE = [(0, 1, 10, 3), (0, 0, 14, 2), (7, 1, 1, 3), (3, 2, 6, 0), (3, 1, 15, 3), (16, 1, 5, 2), (8, 1, 7, 3),
          (7, 0, 10, 2), (7, 2, 15, 0)]
MULTI = [
    [[(0, 3, 5, 0), (0, 3, 5, 1)], [(5, 1, 0, 2), (5, 1, 0, 3)]],
    [[(0, 2, 8, 0), (0, 2, 8, 3)], [(8, 0, 0, 1), (8, 0, 0, 2)]],
    [[(3, 0, 8, 1), (3, 0, 8, 2)], [(8, 2, 3, 0), (8, 2, 3, 3)]],
    [[(11, 2, 12, 0), (11, 2, 12, 3)], [(12, 0, 11, 1), (12, 0, 11, 2)]],
    [[(11, 1, 16, 2), (11, 1, 16, 3)], [(16, 3, 11, 0), (16, 3, 11, 1)]],
    [[(12, 0, 16, 1), (12, 0, 16, 2)], [(12, 1, 16, 2), (12, 1, 16, 3)], [(16, 2, 12, 0), (16, 2, 12, 3)],
     [(16, 3, 12, 0), (16, 3, 12, 1)]],
]
BRANCHES = list(itertools.product(*[range(len(p)) for p in MULTI]))  # 128
NZ = 39


def Xof(z):
    X = E1.copy()
    for a, i in enumerate(CORE):
        X[i] += z[3 * a:3 * a + 3]
    return X


def vert(X, i, k):
    return X[i, :2] + rot(X[i, 2]) @ EPS[k]


def rows(z, dL, branch, drop=()):
    X = Xof(z)
    L = U + dL
    out = []
    for (i, k, typ) in WALLS:
        P = vert(X, i, k)
        out.append({'x>=0': P[0], 'y>=0': P[1], 'x<=L': L - P[0], 'y<=L': L - P[1]}[typ])
    pr = list(SINGLE)
    for p, opt in zip(MULTI, branch):
        pr += p[opt]
    for (o, m, q, k) in pr:
        n = rot(X[o, 2]) @ N0[m]
        out.append(n @ (vert(X, q, k) - X[o, :2]) - 0.5)
    if 'S4' not in drop:
        n = rot(X[8, 2]) @ N0[3]
        out.append(n @ (vert(X, 16, 1) - X[8, :2]) - 1.5)
    if 'S13' not in drop:
        n = rot(X[3, 2]) @ N0[3]
        out.append(n @ (vert(X, 12, 1) - X[3, :2]) - 1.5)
    if 'shelf' not in drop:
        out.append(X[6, 1] - 0.5 * np.cos(X[6, 2]) - 1.0)
    return np.array(out)


def iso(rng, nt, rad=0.01, drop=(), branches=None):
    """max sigma*z_j over the chart at d_L <= 0 (variables z, dL with dL <= 0)."""
    best = []
    branches = BRANCHES if branches is None else branches
    for b in branches:
        for t in range(nt):
            j = rng.integers(NZ); s = rng.choice([-1, 1])
            v0 = np.concatenate([rng.uniform(-rad, rad, NZ) * 0.3, [0.0]])
            cons = [{'type': 'ineq', 'fun': lambda v, b=b: rows(v[:NZ], v[NZ], b, drop)}]
            bnds = [(-rad, rad)] * NZ + [(-rad, 0.0)]
            res = minimize(lambda v: -s * v[j], v0, bounds=bnds, constraints=cons, method='SLSQP',
                           options={'maxiter': 300, 'ftol': 1e-14})
            v = res.x
            viol = rows(v[:NZ], v[NZ], b, drop).min()
            zmax = np.abs(v[:NZ]).max()
            best.append(dict(branch=list(map(int, b)), j=int(j), s=int(s), obj=float(s * v[j]), zmax=float(zmax),
                             dL=float(v[NZ]), minrow=float(viol)))
    return best


def growth(rng, delta, nt, drop=(), branches=None, js=None):
    out = []
    branches = BRANCHES if branches is None else branches
    for b in branches:
        tg = [(j, s) for j in range(NZ) for s in (-1, 1)] if js is None else js
        if nt is not None:
            idx = rng.choice(len(tg), size=min(nt, len(tg)), replace=False)
            tg = [tg[i] for i in idx]
        for (j, s) in tg:
            v0 = np.concatenate([rng.uniform(-delta, delta, NZ) * 0.3, [0.05 * delta]])
            v0[j] = s * delta
            cons = [{'type': 'ineq', 'fun': lambda v, b=b: rows(v[:NZ], v[NZ], b, drop)}]
            bnds = [(-delta, delta)] * NZ + [(-0.1, 0.1)]
            bnds[j] = (s * delta, s * delta)
            res = minimize(lambda v: v[NZ], v0, jac=lambda v: np.eye(NZ + 1)[NZ], bounds=bnds, constraints=cons,
                           method='SLSQP', options={'maxiter': 300, 'ftol': 1e-15})
            v = res.x
            mr = rows(v[:NZ], v[NZ], b, drop).min()
            out.append(dict(branch=list(map(int, b)), j=int(j), s=int(s), dL=float(v[NZ]),
                            ratio=float(v[NZ] / delta), minrow=float(mr)))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    rng = np.random.default_rng(int(sys.argv[2]))
    t0 = time.time()
    if mode == 'iso':
        drop = tuple(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] != '-' else ()
        out = iso(rng, 3, drop=drop)
        feas = [o for o in out if o['minrow'] >= -1e-10]
        m = max(feas, key=lambda o: o['zmax']) if feas else None
        print('iso drop=', drop, 'runs', len(out), 'feasible', len(feas), 'max |z| over feasible:',
              None if m is None else (m['zmax'], m['dL'], m['minrow'], m['branch']))
        fn = f'chart_iso_drop{"-".join(drop) or "none"}.json'
    elif mode == 'growth':
        delta = float(sys.argv[3])
        drop = tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[4] != '-' else ()
        nt = int(sys.argv[5]) if len(sys.argv) > 5 else 6
        out = growth(rng, delta, nt, drop=drop)
        feas = [o for o in out if o['minrow'] >= -1e-10]
        m = min(feas, key=lambda o: o['ratio']) if feas else None
        print('growth delta', delta, 'drop', drop, 'runs', len(out), 'feasible', len(feas), 'min ratio dL/delta:',
              None if m is None else (m['ratio'], m['j'], m['s'], m['branch'], m['minrow']))
        fn = f'chart_growth_d{delta}_drop{"-".join(drop) or "none"}.json'
    json.dump(out, open(fn, 'w'))
    print('time %.1fs wrote %s' % (time.time() - t0, fn))
