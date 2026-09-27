"""le7-transit NLP toolkit (FLOAT).  Pose vector X = [x_0..x_16, y_0..y_16, t_0..t_16] (C convention).

polish_free(X, lo, hi):  min L over poses + one free separating line per near pair (C's polish, SLSQP),
                         optional box bounds on the angles.  Genuine packings (checked by exact-formula SAT gaps).
polish_typed(X, typ, lo, hi): min L with the SEPARATION TYPE fixed: pair (q, o) separated along the face normal
                         n = R(t_q + k pi/2) e_x of square q (all 4 vertices of o on the far side of q's face).
                         Pairs not in typ are ignored (relaxation); final genuine-overlap check reported.
All results are FLOAT evidence (local NLP optima = upper estimates of box minima).
"""
import math
import numpy as np
from scipy.optimize import minimize

n = 17
U = 4.675530093604550951634
EV = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) * 0.5


def hfun(t):
    return 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))


def bbox_side(X):
    t = X[2 * n:3 * n]; h = hfun(t)
    x, y = X[:n], X[n:2 * n]
    return max((x + h).max() - (x - h).min(), (y + h).max() - (y - h).min())


def normalize(X):
    X = np.array(X, float).copy()
    t = X[2 * n:3 * n]; h = hfun(t)
    X[:n] -= (X[:n] - h).min(); X[n:2 * n] -= (X[n:2 * n] - h).min()
    return X, bbox_side(X)


def pair_gaps(X):
    x, y, t = X[:n], X[n:2 * n], X[2 * n:3 * n]
    dx = x[None, :] - x[:, None]; dy = y[None, :] - y[:, None]
    ci, si = np.cos(t)[:, None], np.sin(t)[:, None]
    cj, sj = np.cos(t)[None, :], np.sin(t)[None, :]
    D = t[None, :] - t[:, None]
    h = 0.5 * (np.abs(np.cos(D)) + np.abs(np.sin(D)))
    pm = np.maximum.reduce([np.abs(ci * dx + si * dy), np.abs(-si * dx + ci * dy), np.abs(cj * dx + sj * dy), np.abs(-sj * dx + cj * dy)])
    M = pm - 0.5 - h
    np.fill_diagonal(M, np.inf)
    return M


def min_gap(X):
    G = pair_gaps(X)
    return float(G[np.triu_indices(n, 1)].min())


def verts(x, y, t):
    c, s = np.cos(t), np.sin(t)
    e = EV[:, 0][None, :]; d = EV[:, 1][None, :]
    vx = x[:, None] + e * c[:, None] - d * s[:, None]
    vy = y[:, None] + e * s[:, None] + d * c[:, None]
    dvx = -e * s[:, None] - d * c[:, None]
    dvy = e * c[:, None] - d * s[:, None]
    return vx, vy, dvx, dvy


def best_line(X, i, j):
    t = X[2 * n:3 * n]
    vx, vy, _, _ = verts(X[:n], X[n:2 * n], t)
    best = None
    for k in (i, j):
        for a in (t[k], t[k] + np.pi / 2):
            nx, ny = math.cos(a), math.sin(a)
            Pi = vx[i] * nx + vy[i] * ny; Pj = vx[j] * nx + vy[j] * ny
            g1 = Pj.min() - Pi.max(); g2 = Pi.min() - Pj.max()
            cand = (g1, a, 0.5 * (Pj.min() + Pi.max())) if g1 >= g2 else (g2, a + np.pi, -0.5 * (Pi.min() + Pj.max()))
            if best is None or cand[0] > best[0]:
                best = cand
    return best[1], best[2]


def _wall_rows(x, y, t, L, J, iL, r0, want_jac):
    vx, vy, dvx, dvy = verts(x, y, t)
    g = np.concatenate([vx.ravel(), vy.ravel(), (L - vx).ravel(), (L - vy).ravel()])
    if not want_jac:
        return g
    idx = np.repeat(np.arange(n), 4); k = np.arange(4 * n); r = r0
    for off, dv, sg in ((0, dvx, 1.0), (n, dvy, 1.0), (0, dvx, -1.0), (n, dvy, -1.0)):
        J[r + k, off + idx] = sg
        J[r + k, 2 * n + idx] = sg * dv.ravel()
        if sg < 0:
            J[r + k, iL] = 1.0
        r += 4 * n
    return g


def polish_free(X, lo=None, hi=None, pair_cut=1.6, maxiter=500, ftol=1e-15):
    X, L0 = normalize(X)
    C = np.stack([X[:n], X[n:2 * n]], 1)
    Dm = np.linalg.norm(C[:, None, :] - C[None, :, :], axis=2)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if Dm[i, j] < pair_cut]
    npair = len(pairs)
    pi = np.array([p[0] for p in pairs], int); pj = np.array([p[1] for p in pairs], int)
    lines = np.array([best_line(X, i, j) for i, j in pairs]).reshape(-1, 2)
    z0 = np.concatenate([X[:n], X[n:2 * n], X[2 * n:3 * n], [L0], lines[:, 0], lines[:, 1]])
    nv = len(z0); iL = 3 * n
    if lo is not None:
        z0[2 * n:3 * n] = np.clip(z0[2 * n:3 * n], lo, hi)

    def unpack(z):
        return z[:n], z[n:2 * n], z[2 * n:3 * n], z[iL], z[iL + 1:iL + 1 + npair], z[iL + 1 + npair:]

    def cons(z):
        x, y, t, L, ph, cc = unpack(z)
        vx, vy, _, _ = verts(x, y, t)
        nx, ny = np.cos(ph), np.sin(ph)
        pvi = vx[pi] * nx[:, None] + vy[pi] * ny[:, None]
        pvj = vx[pj] * nx[:, None] + vy[pj] * ny[:, None]
        return np.concatenate([vx.ravel(), vy.ravel(), (L - vx).ravel(), (L - vy).ravel(),
                               (cc[:, None] - pvi).ravel(), (pvj - cc[:, None]).ravel()])

    def jac(z):
        x, y, t, L, ph, cc = unpack(z)
        m = 16 * n + 8 * npair
        J = np.zeros((m, nv))
        _wall_rows(x, y, t, L, J, iL, 0, True)
        vx, vy, dvx, dvy = verts(x, y, t)
        r = 16 * n
        nx, ny = np.cos(ph), np.sin(ph)
        ar = np.arange(npair)
        for q, sg in ((pi, -1.0), (pj, 1.0)):
            for v in range(4):
                rows = r + ar * 4 + v
                J[rows, q] = sg * nx
                J[rows, n + q] = sg * ny
                J[rows, 2 * n + q] = sg * (nx * dvx[q, v] + ny * dvy[q, v])
                J[rows, iL + 1 + ar] = sg * (-ny * vx[q, v] + nx * vy[q, v])
                J[rows, iL + 1 + npair + ar] = -sg
            r += 4 * npair
        return J

    gobj = np.zeros(nv); gobj[iL] = 1.0
    bnds = [(None, None)] * nv
    if lo is not None:
        for i in range(n):
            bnds[2 * n + i] = (float(lo[i]), float(hi[i]))
    res = minimize(lambda z: z[iL], z0, jac=lambda z: gobj, constraints=[{'type': 'ineq', 'fun': cons, 'jac': jac}],
                   bounds=bnds if lo is not None else None, method='SLSQP', options={'maxiter': maxiter, 'ftol': ftol})
    z = res.x
    Xp = np.concatenate([z[:n], z[n:2 * n], z[2 * n:3 * n]])
    Xp, Leff = normalize(Xp)
    return dict(X=Xp, L=float(Leff), maxover=max(0.0, -min_gap(Xp)), success=bool(res.success), nit=int(res.nit))


def polish_free_robust(X, lo=None, hi=None, rounds=3, pair_cut=1.6, **kw):
    best = None; cur = X; cut = pair_cut
    for r in range(rounds):
        out = polish_free(cur, lo, hi, pair_cut=cut, **kw)
        if out['maxover'] < 1e-10:
            if best is None or out['L'] < best['L']:
                best = out
            if r >= 1 and best is not None and abs(out['L'] - best['L']) < 1e-12:
                break
            cur = out['X']
        else:
            cut += 0.4
    return best if best is not None else out


# ------------------------------------------------------------------ separation types
def single_type(X, cut=1.75):
    """for every pair with centre distance < cut: the SAT axis with the largest separation at X, as (q, o, k):
    o lies beyond the face of q with outer normal R(t_q + k pi/2) e_x.  Returns list of (q, o, k, gap)."""
    x, y, t = X[:n], X[n:2 * n], X[2 * n:3 * n]
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = x[j] - x[i], y[j] - y[i]
            if dx * dx + dy * dy >= cut * cut:
                continue
            D = t[j] - t[i]
            h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
            best = None
            for q, o, sgn in ((i, j, 1.0), (j, i, -1.0)):
                for k in range(4):
                    a = t[q] + k * np.pi / 2
                    pr = sgn * (math.cos(a) * dx + math.sin(a) * dy)
                    g = pr - 0.5 - h
                    if best is None or g > best[3]:
                        best = (q, o, k, g)
            out.append(best)
    return out


def polish_typed(X, typ, lo=None, hi=None, maxiter=500, ftol=1e-15):
    X, L0 = normalize(X)
    nt = len(typ)
    tq = np.array([a[0] for a in typ], int); to = np.array([a[1] for a in typ], int); tk = np.array([a[2] for a in typ], float)
    z0 = np.concatenate([X, [L0]]); nv = len(z0); iL = 3 * n
    if lo is not None:
        z0[2 * n:3 * n] = np.clip(z0[2 * n:3 * n], lo, hi)

    def cons(z):
        x, y, t, L = z[:n], z[n:2 * n], z[2 * n:3 * n], z[iL]
        vx, vy, _, _ = verts(x, y, t)
        g = [vx.ravel(), vy.ravel(), (L - vx).ravel(), (L - vy).ravel()]
        a = t[tq] + tk * np.pi / 2
        nx, ny = np.cos(a), np.sin(a)
        pr = nx[:, None] * (vx[to] - x[tq][:, None]) + ny[:, None] * (vy[to] - y[tq][:, None]) - 0.5
        g.append(pr.ravel())
        return np.concatenate(g)

    def jac(z):
        x, y, t, L = z[:n], z[n:2 * n], z[2 * n:3 * n], z[iL]
        J = np.zeros((16 * n + 4 * nt, nv))
        _wall_rows(x, y, t, L, J, iL, 0, True)
        vx, vy, dvx, dvy = verts(x, y, t)
        a = t[tq] + tk * np.pi / 2
        nx, ny = np.cos(a), np.sin(a)
        ar = np.arange(nt); r = 16 * n
        for v in range(4):
            rows = r + ar * 4 + v
            ux = vx[to, v] - x[tq]; uy = vy[to, v] - y[tq]
            J[rows, tq] += -nx; J[rows, n + tq] += -ny
            J[rows, to] += nx; J[rows, n + to] += ny
            J[rows, 2 * n + tq] += -ny * ux + nx * uy
            J[rows, 2 * n + to] += nx * dvx[to, v] + ny * dvy[to, v]
        return J

    gobj = np.zeros(nv); gobj[iL] = 1.0
    bnds = [(None, None)] * nv
    if lo is not None:
        for i in range(n):
            bnds[2 * n + i] = (float(lo[i]), float(hi[i]))
    res = minimize(lambda z: z[iL], z0, jac=lambda z: gobj, constraints=[{'type': 'ineq', 'fun': cons, 'jac': jac}],
                   bounds=bnds if lo is not None else None, method='SLSQP', options={'maxiter': maxiter, 'ftol': ftol})
    z = res.x
    Xp, Leff = normalize(z[:3 * n])
    cv = cons(np.concatenate([Xp, [Leff]]))
    return dict(X=Xp, L=float(Leff), Lvar=float(z[iL]), maxviol=float(max(0.0, -cv.min())), genuine_maxover=max(0.0, -min_gap(Xp)),
                success=bool(res.success), nit=int(res.nit))


def tilts_deg(X):
    a = np.degrees(X[2 * n:3 * n]) % 90.0
    return np.where(a > 45.0, a - 90.0, a)


def lp_fixed(X, typ):
    """LP at the angles of X: min L over centres s.t. typed separations (h-form) + walls.  Returns value, sep duals, wall duals
    (wall duals ordered [x>=h, x<=L-h, y>=h, y<=L-h] per square)."""
    from scipy.optimize import linprog
    t = X[2 * n:]
    h = hfun(t)
    nv = 2 * n + 1
    rows, rhs = [], []
    for (q, o, k) in [(a[0], a[1], a[2]) for a in typ]:
        ang = t[q] + k * np.pi / 2
        nx, ny = math.cos(ang), math.sin(ang)
        D = t[o] - t[q]
        hh = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
        r = np.zeros(nv); r[o] = -nx; r[n + o] = -ny; r[q] = nx; r[n + q] = ny
        rows.append(r); rhs.append(-(0.5 + hh))
    for i in range(n):
        for ax in (0, 1):
            r = np.zeros(nv); r[ax * n + i] = -1.0; rows.append(r); rhs.append(-h[i])
            r = np.zeros(nv); r[ax * n + i] = 1.0; r[2 * n] = -1.0; rows.append(r); rhs.append(-h[i])
    c = np.zeros(nv); c[2 * n] = 1.0
    res = linprog(c, A_ub=np.array(rows), b_ub=np.array(rhs), bounds=[(None, None)] * nv, method='highs')
    duals = -res.ineqlin.marginals
    return float(res.fun), duals[:len(typ)], duals[len(typ):]


def contacts(X, typ_like=None, tol=1e-6, cut=1.75):
    """pairs in contact at X (best SAT axis, gap <= tol) as (q, o, k, gap)."""
    T = single_type(X, cut)
    return [a for a in T if a[3] <= tol]
