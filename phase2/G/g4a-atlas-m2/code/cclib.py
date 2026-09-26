"""b2-chain-census library (FLOAT census tool).

Squares are given as rows (x, y, theta): centre and rotation (radians).  Container [0,L]^2.
Contents
  * contact rows (gradients of active constraints g_k >= 0 in the variables (x_1..x_n, y_1..y_n, th_1..th_n, L)),
    vertex-on-edge and vertex-on-wall rows; vertex-vertex contacts detected (>=2 separating directions)
    and treated as disjunctions (skipped in the first pass, as in probe-structure/stress.py);
  * stress polytopes  P  = {lam >= 0 : A lam = e_L}          (full KKT: force + torque balance)
                      P_T = {lam >= 0 : A_T lam = e_L}        (translational only = fixed angles)
    both bounded (dilation argument, see taxonomy.md), rigorous per-row bound lam_k <= L / d_k,
    d_k = grad g_k . v_dil, v_dil = (x, y, 0, L);
  * minimal-square-support stresses via MILP (inclusion-minimal square sets that alone carry an
    L-stress) = minimal L-determining substructures; enumeration by no-good cuts;
  * straight LAYERED CHAIN bound (potential DAG in directions e_x, e_y, u with exact mixing
    a_i(u) = c a_i(x) + s a_i(y) + (c w_i(x) + s w_i(y) - w_i(u))/2), scanned over all directions u.
All numbers produced by this file are FLOAT.
"""
import math
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
import numba

EV = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) * 0.5
DEG = math.pi / 180


def verts(P):
    P = np.asarray(P, float)
    x, y, t = P[:, 0], P[:, 1], P[:, 2]
    c, s = np.cos(t), np.sin(t)
    out = np.zeros((len(P), 4, 2))
    for k, (e, d) in enumerate(EV):
        out[:, k, 0] = x + e * c - d * s
        out[:, k, 1] = y + e * s + d * c
    return out


def vgrad(t, k):
    c, s = math.cos(t), math.sin(t)
    e, d = EV[k]
    return np.array([-e * s - d * c, e * c - d * s])


def normalize(P):
    P = np.array(P, float)
    V = verts(P)
    mn = V.reshape(-1, 2).min(0)
    mx = V.reshape(-1, 2).max(0)
    P[:, 0] -= mn[0]
    P[:, 1] -= mn[1]
    w, h = mx - mn
    return P, float(max(w, h)), float(w), float(h)


def signed_tilt_deg(t):
    d = math.degrees(t) % 90.0
    if d > 45.0:
        d -= 90.0
    return d


def pair_sep(P):
    P = np.asarray(P, float)
    n = len(P)
    t = P[:, 2]
    c, s = np.cos(t), np.sin(t)
    U = np.stack([c, s], 1)
    Vv = np.stack([-s, c], 1)
    C = P[:, :2]
    sep = np.full((n, n), np.inf)
    for i in range(n):
        for j in range(i + 1, n):
            d = C[j] - C[i]
            best = -np.inf
            for nv in (U[i], Vv[i], U[j], Vv[j]):
                hi = 0.5 * (abs(nv @ U[i]) + abs(nv @ Vv[i]))
                hj = 0.5 * (abs(nv @ U[j]) + abs(nv @ Vv[j]))
                g = abs(nv @ d) - hi - hj
                best = max(best, g)
            sep[i, j] = sep[j, i] = best
    return sep


def contact_rows(P, L, tol=1e-7):
    """Return list of row dicts.  Row k: g (3n+1 gradient), kind ('wall'/'pair'), sq (squares), pt (contact point),
    nrm (unit force direction acting on sq[0]), vv (vertex-vertex/disjunctive flag), desc."""
    P = np.asarray(P, float)
    n = len(P)
    V = verts(P)
    C = P[:, :2]
    t = P[:, 2]
    rows = []
    for i in range(n):
        for k in range(4):
            dv = vgrad(t[i], k)
            for ax in (0, 1):
                e = np.zeros(2); e[ax] = 1.0
                if V[i, k, ax] < tol:
                    g = np.zeros(3 * n + 1); g[ax * n + i] = 1; g[2 * n + i] = dv[ax]
                    rows.append(dict(g=g, kind='wall', wall='LB'[ax], sq=(i,), pt=V[i, k].copy(), nrm=e.copy(), vv=False,
                                     desc=('wall', i, 'LB'[ax], k)))
                if V[i, k, ax] > L - tol:
                    g = np.zeros(3 * n + 1); g[ax * n + i] = -1; g[2 * n + i] = -dv[ax]; g[3 * n] = 1
                    rows.append(dict(g=g, kind='wall', wall='RT'[ax], sq=(i,), pt=V[i, k].copy(), nrm=-e, vv=False,
                                     desc=('wall', i, 'RT'[ax], k)))
    sep = pair_sep(P)
    for i in range(n):
        for j in range(i + 1, n):
            if sep[i, j] > tol:
                continue
            dirs = []
            for a, b in ((i, j), (j, i)):
                for ang in (t[b], t[b] + np.pi / 2, t[b] + np.pi, t[b] + 1.5 * np.pi):
                    nb = np.array([math.cos(ang), math.sin(ang)])
                    if ((V[a] - C[b]) @ nb).min() - 0.5 >= -tol:
                        a0 = ang % np.pi
                        if not any(min(abs(a0 - d), np.pi - abs(a0 - d)) < 1e-6 for d in dirs):
                            dirs.append(a0)
            vv = len(dirs) >= 2
            for a, b in ((i, j), (j, i)):
                for ang in (t[b], t[b] + np.pi / 2, t[b] + np.pi, t[b] + 1.5 * np.pi):
                    nb = np.array([math.cos(ang), math.sin(ang)])
                    tb = np.array([-nb[1], nb[0]])
                    if ((V[a] - C[b]) @ nb).min() - 0.5 < -tol:
                        continue
                    for k in range(4):
                        r = V[a, k] - C[b]
                        dn = nb @ r - 0.5
                        dt = tb @ r
                        if abs(dn) < tol and abs(dt) <= 0.5 + tol:
                            g = np.zeros(3 * n + 1)
                            g[a] += nb[0]; g[n + a] += nb[1]; g[2 * n + a] += nb @ vgrad(t[a], k)
                            g[b] -= nb[0]; g[n + b] -= nb[1]; g[2 * n + b] += tb @ r
                            rows.append(dict(g=g, kind='pair', sq=(a, b), pt=V[a, k].copy(), nrm=nb.copy(), vv=vv,
                                             desc=('pair', a, b, k)))
    out = []
    for r in rows:
        if not any(np.allclose(r['g'], q['g'], atol=1e-12) for q in out):
            out.append(r)
    return out


def dil_weights(P, L, rows):
    """d_k = grad g_k . v_dil with v_dil = (x, y, 0, L). Positive for every active row (proof in taxonomy.md)."""
    n = len(P)
    v = np.concatenate([P[:, 0], P[:, 1], np.zeros(n), [L]])
    return np.array([r['g'] @ v for r in rows])


def build_A(rows, n, mode):
    A = np.array([r['g'] for r in rows]).T  # (3n+1, m)
    if mode == 'full':
        return A
    idx = list(range(2 * n)) + [3 * n]
    return A[idx, :]


def e_vec(n, mode):
    if mode == 'full':
        e = np.zeros(3 * n + 1)
    else:
        e = np.zeros(2 * n + 1)
    e[-1] = 1.0
    return e


def lp_feasible(A, e, cols=None):
    m = A.shape[1]
    if cols is None:
        cols = np.arange(m)
    res = linprog(np.zeros(len(cols)), A_eq=A[:, cols], b_eq=e, bounds=[(0, None)] * len(cols), method='highs')
    return res.status == 0, (res.x if res.status == 0 else None)


def max_support(A, e, cap=1e-3, cols=None):
    m = A.shape[1]
    if cols is None:
        cols = np.arange(m)
    k = len(cols)
    Ak = A[:, cols]
    c = np.concatenate([np.zeros(k), -np.ones(k)])
    Aeq = np.hstack([Ak, np.zeros((A.shape[0], k))])
    Aub = np.hstack([-np.eye(k), np.eye(k)])
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(k), A_eq=Aeq, b_eq=e, bounds=[(0, None)] * k + [(0, cap)] * k,
                  method='highs')
    if res.status != 0:
        return None, None
    lam = res.x[:k]
    pos = lam > 1e-9
    for q in np.where(~pos)[0]:
        cq = np.zeros(k); cq[q] = -1
        r2 = linprog(cq, A_eq=Ak, b_eq=e, bounds=[(0, None)] * k, method='highs')
        if r2.status == 0 and r2.x[q] > 1e-9:
            pos[q] = True
    full = np.zeros(m); full[cols] = lam
    posf = np.zeros(m, bool); posf[cols] = pos
    return full, posf


def minimal_supports(A, e, rows, n, M, cols, max_sol=40, extra=3, time_limit=20.0, forced=None, allowed_sq=None):
    """Enumerate inclusion-minimal square sets S (in nondecreasing |S|) such that some lam >= 0 with A lam = e
    is supported on rows whose squares lie in S.  cols: candidate rows.  M: per-row bound on lam (all rows).
    forced: squares forced into S. allowed_sq: restrict S to this set.
    Returns list of (S, lam, status) ; enumeration stops at max_sol, or when |S| > min|S| + extra, or infeasible."""
    cols = np.asarray(cols, int)
    k = len(cols)
    nz = n
    nv = k + nz
    c = np.concatenate([np.zeros(k), np.ones(nz)])
    Aeq = np.hstack([A[:, cols], np.zeros((A.shape[0], nz))])
    base = [LinearConstraint(Aeq, e, e)]
    link = []
    for q, col in enumerate(cols):
        for i in rows[col]['sq']:
            r = np.zeros(nv); r[q] = 1.0; r[k + i] = -M[col]
            link.append(r)
    base.append(LinearConstraint(np.array(link), -np.inf, 0.0))
    lb = np.zeros(nv); ub = np.concatenate([M[cols], np.ones(nz)])
    if forced is not None:
        for i in forced:
            lb[k + i] = 1.0
    if allowed_sq is not None:
        for i in range(nz):
            if i not in allowed_sq:
                ub[k + i] = 0.0
    integ = np.concatenate([np.zeros(k), np.ones(nz)])
    sols = []
    cut_rows, cut_rhs = [], []
    best = None
    status = 'done'
    while len(sols) < max_sol:
        allc = list(base)
        if cut_rows:
            allc.append(LinearConstraint(np.array(cut_rows), -np.inf, np.array(cut_rhs, float)))
        res = milp(c, constraints=allc, integrality=integ, bounds=Bounds(lb, ub),
                   options=dict(time_limit=time_limit, disp=False, mip_rel_gap=0.0))
        if res.x is None:
            status = 'exhausted' if res.status == 2 else ('timeout' if res.status == 1 else 'fail%d' % res.status)
            break
        if res.status != 0:
            status = 'timeout'
            break
        z = res.x[k:]
        S = tuple(int(i) for i in np.where(z > 0.5)[0])
        if best is None:
            best = len(S)
        if len(S) > best + extra:
            status = 'size-cap'
            break
        lam = np.zeros(A.shape[1]); lam[cols] = res.x[:k]
        sols.append((S, lam))
        r = np.zeros(nv)
        for i in S:
            r[k + i] = 1.0
        cut_rows.append(r); cut_rhs.append(len(S) - 1)
    else:
        status = 'max-sol'
    return sols, status


def rows_within(rows, S, cols):
    S = set(S)
    return np.array([q for q in cols if set(rows[q]['sq']) <= S], int)


# ---------------------------------------------------------------- straight layered chain (potential DAG)
@numba.njit(cache=True)
def _potentials(a, b, w, cont, c, s, tol, mixing):
    # a,b,w: (3,n) projections for directions x,y,u (u = (c,s), c,s >= 0); cont: container projection lengths (3,)
    n = a.shape[1]
    pi = np.zeros((3, n))
    sg = np.zeros((3, n))
    for d in range(3):
        order = np.argsort(a[d])
        for ii in range(n):
            i = order[ii]
            best = 0.0
            for jj in range(n):
                j = jj
                if j != i and b[d, j] <= a[d, i] + tol:
                    v = pi[d, j] + w[d, j]
                    if v > best:
                        best = v
            if d == 2 and mixing:
                v = c * pi[0, i] + s * pi[1, i] + 0.5 * (c * w[0, i] + s * w[1, i] - w[2, i])
                if v > best:
                    best = v
            pi[d, i] = best
        order2 = np.argsort(-b[d])
        for ii in range(n):
            i = order2[ii]
            best = 0.0
            for j in range(n):
                if j != i and a[d, j] >= b[d, i] - tol:
                    v = sg[d, j] + w[d, j]
                    if v > best:
                        best = v
            if d == 2 and mixing:
                v = c * sg[0, i] + s * sg[1, i] + 0.5 * (c * w[0, i] + s * w[1, i] - w[2, i])
                if v > best:
                    best = v
            sg[d, i] = best
    return pi, sg


def projections(V, c, s):
    D = np.array([[1.0, 0.0], [0.0, 1.0], [c, s]])
    pr = np.einsum('ikx,dx->dik', V, D)  # (3,n,4)
    a = pr.min(2); b = pr.max(2)
    return a, b, b - a


def chain_bound(V, L, phi, tol=1e-7, mixing=True):
    c, s = math.cos(phi), math.sin(phi)
    c = max(c, 0.0); s = max(s, 0.0)
    a, b, w = projections(V, c, s)
    cont = np.array([L, L, L * (c + s)])
    pi, sg = _potentials(a, b, w, cont, c, s, tol, mixing)
    tot = pi[2] + w[2] + sg[2]
    i = int(np.argmax(tot))
    return float(tot[i] / (c + s)), i


def chain_trace(V, L, phi, tol=1e-7, mixing=True, axis_idx=None):
    """Recompute potentials in python with back-pointers and return a readable chain description."""
    c, s = max(math.cos(phi), 0.0), max(math.sin(phi), 0.0)
    a, b, w = projections(V, c, s)
    n = V.shape[0]
    pi = np.zeros((3, n)); sg = np.zeros((3, n))
    ptr = {}; sptr = {}
    for d in range(3):
        for i in np.argsort(a[d]):
            best, arg = 0.0, ('anchor',)
            for j in range(n):
                if j != i and b[d, j] <= a[d, i] + tol:
                    v = pi[d, j] + w[d, j]
                    if v > best + 1e-15:
                        best, arg = v, ('prev', j)
            if d == 2 and mixing:
                v = c * pi[0, i] + s * pi[1, i] + 0.5 * (c * w[0, i] + s * w[1, i] - w[2, i])
                if v > best + 1e-12:
                    best, arg = v, ('mix',)
            pi[d, i] = best; ptr[(d, i)] = arg
        for i in np.argsort(-b[d]):
            best, arg = 0.0, ('anchor',)
            for j in range(n):
                if j != i and a[d, j] >= b[d, i] - tol:
                    v = sg[d, j] + w[d, j]
                    if v > best + 1e-15:
                        best, arg = v, ('next', j)
            if d == 2 and mixing:
                v = c * sg[0, i] + s * sg[1, i] + 0.5 * (c * w[0, i] + s * w[1, i] - w[2, i])
                if v > best + 1e-12:
                    best, arg = v, ('mix',)
            sg[d, i] = best; sptr[(d, i)] = arg
    tot = pi[2] + w[2] + sg[2]
    i0 = int(np.argmax(tot))
    names = 'xyu'

    def back(d, i):
        arg = ptr[(d, i)]
        if arg[0] == 'anchor':
            return [('anchor-lo', names[d])]
        if arg[0] == 'prev':
            return back(d, arg[1]) + [(names[d], arg[1])]
        # mix at i: both x and y sub-chains
        return [('mix-lo', i, {'x': back(0, i) + [('x', i)], 'y': back(1, i) + [('y', i)]})]

    def fwd(d, i):
        arg = sptr[(d, i)]
        if arg[0] == 'anchor':
            return [('anchor-hi', names[d])]
        if arg[0] == 'next':
            return [(names[d], arg[1])] + fwd(d, arg[1])
        return [('mix-hi', i, {'x': [('x', i)] + fwd(0, i), 'y': [('y', i)] + fwd(1, i)})]

    lo = back(2, i0)
    hi = fwd(2, i0)
    return dict(bound=float(tot[i0] / (c + s)), center=i0, lo=lo, hi=hi,
                pi=float(pi[2, i0]), w=float(w[2, i0]), sg=float(sg[2, i0]))


def best_straight_chain(P, L, step_deg=0.01, tol=1e-7, mixing=True, refine=True):
    """Scan directions phi in [0,90] deg for P and its mirror image (x -> L-x); also all face-normal directions.
    Returns dict with best bound and argmax direction (in original frame, phi in [0,180))."""
    res = []
    for mirror in (False, True):
        Q = np.array(P, float)
        if mirror:
            Q[:, 0] = L - Q[:, 0]
            Q[:, 2] = np.pi - Q[:, 2]
        V = verts(Q)
        grid = np.arange(0.0, 90.0 + 1e-9, step_deg)
        faces = np.array([math.degrees(t) % 90.0 for t in Q[:, 2]])
        cand = np.unique(np.concatenate([grid, faces, [0.0, 45.0, 90.0]]))
        vals = np.array([chain_bound(V, L, math.radians(p), tol, mixing)[0] for p in cand])
        order = np.argsort(-vals)[:6]
        for o in order:
            p = cand[o]; v = vals[o]
            if refine:
                lo, hi = max(0.0, p - step_deg), min(90.0, p + step_deg)
                ps = np.linspace(lo, hi, 201)
                vv = np.array([chain_bound(V, L, math.radians(q), tol, mixing)[0] for q in ps])
                j = int(np.argmax(vv))
                if vv[j] > v:
                    p, v = ps[j], vv[j]
            phi_orig = p if not mirror else 180.0 - p
            res.append((v, p, mirror, phi_orig))
    res.sort(key=lambda r: -r[0])
    v, p, mirror, phi_orig = res[0]
    Q = np.array(P, float)
    if mirror:
        Q[:, 0] = L - Q[:, 0]
        Q[:, 2] = np.pi - Q[:, 2]
    tr = chain_trace(verts(Q), L, math.radians(p), tol, mixing)
    # best bound restricted to axis directions and to face-normal directions of tilted squares
    return dict(bound=v, phi_frame=p, mirror=mirror, phi=phi_orig, trace=tr, top=[(float(a), float(b), bool(c), float(d)) for a, b, c, d in res[:6]])


def axis_chain_bounds(P, L, tol=1e-7):
    V = verts(P)
    bx, _ = chain_bound(V, L, 0.0, tol, False)
    by, _ = chain_bound(V, L, math.pi / 2, tol, False)
    return bx, by
