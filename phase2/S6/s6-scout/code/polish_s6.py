"""S6 copy of phase1/C/code/polish.py with angle bounds (tb) and wall-pin equalities (pins).\nHigh-accuracy polish (SLSQP, separating line per near pair), descent filter, invariants, dedup key.

polish(): minimise L over poses + one separating line (phi, c) per near pair; all 4 vertices of each square
inside [0,L]^2; vertices of i on the <=c side, of j on the >=c side.  Returns float-feasible config
(verified by the exact-formula SAT gap in float) and its bbox side.
descent_filter(): K times {random pose noise, dilation to restore feasibility, re-polish}; if any L drops by
more than tol the point was a stall -> continue from the lower point.  A point surviving K tries is
'descent-stable' (FLOAT evidence of a local minimum, not a proof).
"""
import numpy as np
import math
import hashlib
from scipy.optimize import minimize
from core_s6 import pair_gaps, sep_min, normalize, bbox_side

EV = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) * 0.5


def verts_of(X, n):
    x, y, t = X[:n], X[n:2 * n], X[2 * n:3 * n]
    c, s = np.cos(t), np.sin(t)
    e = EV[:, 0][None, :]
    d = EV[:, 1][None, :]
    vx = x[:, None] + e * c[:, None] - d * s[:, None]
    vy = y[:, None] + e * s[:, None] + d * c[:, None]
    return vx, vy


def best_line(X, n, i, j):
    t = X[2 * n:3 * n]
    vx, vy = verts_of(X, n)
    best = None
    for k in (i, j):
        for a in (t[k], t[k] + np.pi / 2):
            nx, ny = math.cos(a), math.sin(a)
            Pi = vx[i] * nx + vy[i] * ny
            Pj = vx[j] * nx + vy[j] * ny
            g1 = Pj.min() - Pi.max()
            g2 = Pi.min() - Pj.max()
            cand = (g1, a, 0.5 * (Pj.min() + Pi.max())) if g1 >= g2 else (g2, a + np.pi, -0.5 * (Pi.min() + Pj.max()))
            if best is None or cand[0] > best[0]:
                best = cand
    return best[1], best[2]


def polish(X, n, pair_cut=1.6, maxiter=400, ftol=1e-16, tb=None, pins=None):
    X, L0 = normalize(X, n)
    C = np.stack([X[:n], X[n:2 * n]], 1)
    D = np.linalg.norm(C[:, None, :] - C[None, :, :], axis=2)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if D[i, j] < pair_cut]
    npair = len(pairs)
    pi = np.array([p[0] for p in pairs], int)
    pj = np.array([p[1] for p in pairs], int)
    lines = np.array([best_line(X, n, i, j) for i, j in pairs]).reshape(-1, 2)
    z0 = np.concatenate([X[:n], X[n:2 * n], X[2 * n:3 * n], [L0], lines[:, 0], lines[:, 1]])
    nv = len(z0)
    iL = 3 * n

    def unpack(z):
        return z[:n], z[n:2 * n], z[2 * n:3 * n], z[iL], z[iL + 1:iL + 1 + npair], z[iL + 1 + npair:]

    def vj(x, y, t):
        c, s = np.cos(t), np.sin(t)
        e = EV[:, 0][None, :]
        d = EV[:, 1][None, :]
        vx = x[:, None] + e * c[:, None] - d * s[:, None]
        vy = y[:, None] + e * s[:, None] + d * c[:, None]
        dvx = -e * s[:, None] - d * c[:, None]
        dvy = e * c[:, None] - d * s[:, None]
        return vx, vy, dvx, dvy

    def cons(z):
        x, y, t, L, ph, cc = unpack(z)
        vx, vy, _, _ = vj(x, y, t)
        nx, ny = np.cos(ph), np.sin(ph)
        pvi = vx[pi] * nx[:, None] + vy[pi] * ny[:, None]
        pvj = vx[pj] * nx[:, None] + vy[pj] * ny[:, None]
        return np.concatenate([vx.ravel(), vy.ravel(), (L - vx).ravel(), (L - vy).ravel(),
                               (cc[:, None] - pvi).ravel(), (pvj - cc[:, None]).ravel()])

    def jac(z):
        x, y, t, L, ph, cc = unpack(z)
        vx, vy, dvx, dvy = vj(x, y, t)
        m = 16 * n + 8 * npair
        J = np.zeros((m, nv))
        r = 0
        idx = np.repeat(np.arange(n), 4)
        k = np.arange(4 * n)
        for off, dv, sg in ((0, dvx, 1.0), (n, dvy, 1.0), (0, dvx, -1.0), (n, dvy, -1.0)):
            J[r + k, off + idx] = sg
            J[r + k, 2 * n + idx] = sg * dv.ravel()
            if sg < 0:
                J[r + k, iL] = 1.0
            r += 4 * n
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

    gobj = np.zeros(nv)
    gobj[iL] = 1.0
    bnds = [(None, None)] * nv
    if tb is not None:
        for k, (lo, hi) in tb.items():
            bnds[2 * n + k] = (lo, hi)
            z0[2 * n + k] = min(max(z0[2 * n + k], lo), hi)
    conlist = [{'type': 'ineq', 'fun': cons, 'jac': jac}]
    if pins is not None:
        rows = []
        for i in range(n):
            for w in range(4):
                if pins[i][w]:
                    rows.append((i, w))
        if rows:
            def ceq(z):
                out = np.empty(len(rows))
                for r, (i, w) in enumerate(rows):
                    p = z[i] if w < 2 else z[n + i]
                    out[r] = p - 0.5 if w % 2 == 0 else z[iL] - 0.5 - p
                return out

            def jeq(z):
                J = np.zeros((len(rows), nv))
                for r, (i, w) in enumerate(rows):
                    col = i if w < 2 else n + i
                    if w % 2 == 0:
                        J[r, col] = 1.0
                    else:
                        J[r, col] = -1.0
                        J[r, iL] = 1.0
                return J
            conlist.append({'type': 'eq', 'fun': ceq, 'jac': jeq})
    res = minimize(lambda z: z[iL], z0, jac=lambda z: gobj,
                   constraints=conlist, bounds=bnds,
                   method='SLSQP', options={'maxiter': maxiter, 'ftol': ftol})
    z = res.x
    Xp = np.concatenate([z[:n], z[n:2 * n], z[2 * n:3 * n]])
    Xp, Leff = normalize(Xp, n)
    G = pair_gaps(Xp, n)
    maxover = float(max(0.0, -np.min(G[np.triu_indices(n, 1)])))
    return dict(X=Xp, L=float(Leff), maxover=maxover, success=bool(res.success), nit=int(res.nit))


def polish_robust(X, n, rounds=3, pair_cut=1.6, **kw):  # kw may carry tb, pins
    best = None
    cur = X
    cut = pair_cut
    for r in range(rounds):
        out = polish(cur, n, pair_cut=cut, **kw)
        if out['maxover'] < 1e-11:
            if best is None or out['L'] < best['L']:
                best = out
            if r >= 1:
                break
            cur = out['X']
        else:
            cut += 0.4
    return best if best is not None else out


def dilate(X, n, f):
    """scale centre positions by f about the container centre (opens every gap)."""
    Y, L = normalize(X, n)
    Y = Y.copy()
    Y[:n] = (Y[:n] - L / 2) * f + L * f / 2
    Y[n:2 * n] = (Y[n:2 * n] - L / 2) * f + L * f / 2
    return normalize(Y, n)


def descent_filter(X, n, rng, K=4, tol=1e-8, sig=(3e-3, 1e-3, 3e-4, 1e-4)):
    """returns (out, n_improvements, stable_flag)."""
    out = polish_robust(X, n)
    if out['maxover'] >= 1e-11:
        return out, 0, False
    nimp = 0
    k = 0
    while k < K:
        s = sig[k % len(sig)]
        Y = out['X'].copy()
        Y[:2 * n] += rng.normal(0, s, 2 * n)
        Y[2 * n:] += rng.normal(0, s, n)
        # restore feasibility by dilation until SAT-feasible
        f = 1.0
        for _ in range(60):
            Z, Lz = dilate(Y, n, f)
            if sep_min(Z, n, Lz) >= 0.0:
                break
            f *= 1.0 + 4 * s
        o2 = polish_robust(Z, n)
        if o2['maxover'] < 1e-11 and o2['L'] < out['L'] - tol:
            out = o2
            nimp += 1
            k = 0
            if nimp > 20:
                break
            continue
        k += 1
    return out, nimp, True


# ------------------------------------------------------------------ invariants / dedup
def tilts(X, n):
    """unsigned tilt in [0,45] degrees (D4-invariant); signed normal form in (-45,45]."""
    d = np.degrees(X[2 * n:3 * n]) % 90.0
    sg = np.where(d > 45.0, d - 90.0, d)
    return np.abs(sg), sg


def contact_graph(X, n, tol=1e-6):
    G = pair_gaps(X, n)
    L = bbox_side(X, n)
    t = X[2 * n:3 * n]
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    walls = np.stack([X[:n] - h < tol, X[:n] + h > L - tol, X[n:2 * n] - h < tol, X[n:2 * n] + h > L - tol], 1)
    A = (np.abs(G) < tol)
    np.fill_diagonal(A, False)
    return A, walls


def graph_hash(X, n, tol=1e-6):
    """relabel- and D4-invariant WL hash of the contact graph (nodes labelled by tilt class, #walls)."""
    A, walls = contact_graph(X, n, tol)
    tau, _ = tilts(X, n)
    lab = [f'{int(round(tau[i] * 2))}:{int(walls[i].sum())}' for i in range(n)]
    for _ in range(4):
        lab = [hashlib.sha1((lab[i] + '|' + ','.join(sorted(lab[j] for j in np.where(A[i])[0]))).encode()).hexdigest()[:12] for i in range(n)]
    return hashlib.sha1(','.join(sorted(lab)).encode()).hexdigest()[:16], int(A.sum() // 2), int(walls.sum())


def key(X, n, L):
    tau, _ = tilts(X, n)
    gh, nc, nw = graph_hash(X, n)
    tm = sorted(round(float(x), 1) for x in tau)
    return dict(L=round(L, 7), tilt_multiset=tm, graph=gh, ncontact=nc, nwall=nw)
