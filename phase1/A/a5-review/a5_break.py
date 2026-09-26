"""a5-adversarial-review: adversarial search for genuine packings near E1 (FLOAT).

Own code (imports only a5_model). Genuine packing = 17 closed unit squares in [0,L]^2, pairwise interior-disjoint.
Non-overlap is modelled by choosing, per pair, one separating edge line (owner o, edge m) and requiring all four
vertices of the other square on the far side (vertex form of SAT, smooth). Lines are re-chosen at the solution and
the problem re-solved (several rounds), so SAT-branch changes are explored. Every reported point is re-checked with
the all-lines support-form test of a5_model.check_packing.

Modes:
  fixed   : minimise L with the core inside the rho-box (fixed-side break attempt).
  dir     : for every chart coordinate j and sign s, fix z_j = s*delta, minimise L (side-growth test).
  target  : minimise a target function (S4, S13, shelfmid, strut/shelf hypothesis slack) at L <= U + 1e-4.
  power   : like fixed but with one square deleted (power control: must find L < U).
"""
import sys
import json
import time
import numpy as np
from scipy.optimize import minimize

from a5_model import E1, U, CORE, NONCORE, EPS, N0, rot, check_packing, pair_best, chart_z, \
    strut_S4, strut_S13, shelfmid, strut_hyp, shelf_hyp, angdiff

J = np.array([[0.0, -1.0], [1.0, 0.0]])
NV = 17 * 3 + 1


def unpack(v):
    return v[:51].reshape(17, 3), v[51]


def select_lines(X, active, near=2.2, slack=0.0, rng=None):
    """choose one separating line per pair with centre distance < near. With rng, pick randomly among lines whose
    support value is within `slack` of the best."""
    rows = []
    for a in range(len(active)):
        i = active[a]
        for b in range(a + 1, len(active)):
            j = active[b]
            if np.linalg.norm(X[i, :2] - X[j, :2]) > near:
                continue
            cands = []
            for (o, q) in ((i, j), (j, i)):
                for m in range(4):
                    n = rot(X[o, 2]) @ N0[m]
                    g = n @ (X[q, :2] - X[o, :2]) - 0.5 - 0.5 * (abs(np.cos(X[q, 2] - X[o, 2])) + abs(np.sin(X[q, 2] - X[o, 2])))
                    cands.append((g, o, m, q))
            cands.sort(reverse=True)
            if rng is not None and slack > 0:
                pool = [c for c in cands if c[0] >= cands[0][0] - slack]
                c = pool[rng.integers(len(pool))]
            else:
                c = cands[0]
            _, o, m, q = c
            for k in range(4):
                rows.append((o, m, q, k))
    return rows


def build(rows, active):
    rows = np.array(rows, dtype=int)
    act = np.array(active, dtype=int)

    def cons(v):
        X, L = unpack(v)
        o, m, q, k = rows.T
        tho, thq = X[o, 2], X[q, 2]
        co, so = np.cos(tho), np.sin(tho)
        n = np.stack([co * N0[m, 0] - so * N0[m, 1], so * N0[m, 0] + co * N0[m, 1]], 1)
        cq, sq = np.cos(thq), np.sin(thq)
        r = EPS[k]
        Rr = np.stack([cq * r[:, 0] - sq * r[:, 1], sq * r[:, 0] + cq * r[:, 1]], 1)
        P = X[q, :2] + Rr
        c1 = np.einsum('ij,ij->i', n, P - X[o, :2]) - 0.5
        # walls for active squares, all 4 vertices
        Xa = X[act]
        ca, sa = np.cos(Xa[:, 2]), np.sin(Xa[:, 2])
        vx = Xa[:, 0:1] + ca[:, None] * EPS[None, :, 0] - sa[:, None] * EPS[None, :, 1]
        vy = Xa[:, 1:2] + sa[:, None] * EPS[None, :, 0] + ca[:, None] * EPS[None, :, 1]
        c2 = np.concatenate([vx.ravel(), vy.ravel(), (L - vx).ravel(), (L - vy).ravel()])
        return np.concatenate([c1, c2])

    def jac(v):
        X, L = unpack(v)
        o, m, q, k = rows.T
        nr = len(rows)
        tho, thq = X[o, 2], X[q, 2]
        co, so = np.cos(tho), np.sin(tho)
        n = np.stack([co * N0[m, 0] - so * N0[m, 1], so * N0[m, 0] + co * N0[m, 1]], 1)
        cq, sq = np.cos(thq), np.sin(thq)
        r = EPS[k]
        Rr = np.stack([cq * r[:, 0] - sq * r[:, 1], sq * r[:, 0] + cq * r[:, 1]], 1)
        P = X[q, :2] + Rr
        Jn = np.stack([-n[:, 1], n[:, 0]], 1)
        JRr = np.stack([-Rr[:, 1], Rr[:, 0]], 1)
        Jm = np.zeros((nr, NV))
        idx = np.arange(nr)
        np.add.at(Jm, (idx, 3 * q), n[:, 0])
        np.add.at(Jm, (idx, 3 * q + 1), n[:, 1])
        np.add.at(Jm, (idx, 3 * o), -n[:, 0])
        np.add.at(Jm, (idx, 3 * o + 1), -n[:, 1])
        np.add.at(Jm, (idx, 3 * q + 2), np.einsum('ij,ij->i', n, JRr))
        np.add.at(Jm, (idx, 3 * o + 2), np.einsum('ij,ij->i', Jn, P - X[o, :2]))
        Xa = X[act]
        na = len(act)
        ca, sa = np.cos(Xa[:, 2]), np.sin(Xa[:, 2])
        # d vx / d th = -sin*e1 - cos*e2 ; d vy / d th = cos*e1 - sin*e2
        dvx = -sa[:, None] * EPS[None, :, 0] - ca[:, None] * EPS[None, :, 1]
        dvy = ca[:, None] * EPS[None, :, 0] - sa[:, None] * EPS[None, :, 1]
        W = np.zeros((4 * na * 4, NV))
        blk = 0
        for sign_L, comp, dv in ((0, 0, dvx), (0, 1, dvy), (1, 0, dvx), (1, 1, dvy)):
            for ia in range(na):
                i = act[ia]
                for kk in range(4):
                    rr = blk + ia * 4 + kk
                    s = -1.0 if sign_L else 1.0
                    W[rr, 3 * i + comp] = s
                    W[rr, 3 * i + 2] = s * dv[ia, kk]
                    if sign_L:
                        W[rr, 51] = 1.0
            blk += na * 4
        return np.vstack([Jm, W])

    return cons, jac


def core_bounds(rho, L_hi=U + 0.2, fix=None, removed=()):
    lb = np.full(NV, -np.inf)
    ub = np.full(NV, np.inf)
    for i in range(17):
        if i in removed:
            lb[3 * i:3 * i + 3] = E1[i] - 1e-12
            ub[3 * i:3 * i + 3] = E1[i] + 1e-12
            continue
        if i in CORE:
            lb[3 * i:3 * i + 3] = E1[i] - rho
            ub[3 * i:3 * i + 3] = E1[i] + rho
        else:
            lb[3 * i:3 * i + 2] = 0.4
            ub[3 * i:3 * i + 2] = U + 0.1
            lb[3 * i + 2] = E1[i, 2] - 0.8
            ub[3 * i + 2] = E1[i, 2] + 0.8
    lb[51], ub[51] = U - 0.2, L_hi
    if fix is not None:
        j, val = fix
        ci = CORE[j // 3]
        comp = j % 3
        lb[3 * ci + comp] = ub[3 * ci + comp] = E1[ci, comp] + val
    return list(zip(lb, ub))


def solve(v0, rho, obj, objgrad, fix=None, removed=(), rounds=3, rng=None, slack=0.0, L_hi=U + 0.2, extra=None):
    active = [i for i in range(17) if i not in removed]
    v = v0.copy()
    bnds = core_bounds(rho, L_hi=L_hi, fix=fix, removed=removed)
    lo = np.array([b[0] for b in bnds]); hi = np.array([b[1] for b in bnds])
    v = np.clip(v, lo, hi)
    res = None
    for rd in range(rounds):
        X, L = unpack(v)
        rows = select_lines(X, active, rng=rng if rd == 0 else None, slack=slack)
        cons, jac = build(rows, active)
        cl = [{'type': 'ineq', 'fun': cons, 'jac': jac}]
        if extra is not None:
            cl += extra
        res = minimize(obj, v, jac=objgrad, bounds=bnds, constraints=cl, method='SLSQP',
                       options={'maxiter': 400, 'ftol': 1e-15})
        v = res.x
    return v, res


def objL(v):
    return v[51]


def gradL(v):
    g = np.zeros(NV); g[51] = 1.0
    return g


def v_of(X, L):
    return np.concatenate([X.ravel(), [L]])


def random_start(rng, rho, L0=U + 0.02, big=False):
    X = E1.copy()
    for i in CORE:
        X[i] += rng.uniform(-rho, rho, 3)
    # non-core: random family-like moves
    s = 0.03 if not big else 0.12
    for i in NONCORE:
        X[i, :2] += rng.uniform(-s, s, 2)
        X[i, 2] += rng.uniform(-0.05, 0.05) * (3 if big else 1)
    return v_of(X, L0)


def mode_fixed(nruns, rho, seed, removed=(), big=False):
    rng = np.random.default_rng(seed)
    out = []
    for r in range(nruns):
        v0 = random_start(rng, rho, big=big)
        for i in removed:
            v0[3 * i:3 * i + 3] = E1[i]
        v, res = solve(v0, rho, objL, gradL, removed=removed, rng=rng, slack=0.02)
        X, L = unpack(v)
        # final genuine check on the active squares only
        Xc = X.copy()
        for i in removed:
            Xc[i] = [-50.0 - 5 * i, -50.0, 0.0]  # park removed squares far away
        ok, wp, ww = check_packing(Xc if removed else X, L, tol=1e-9)
        if removed:
            # recompute wall check ignoring parked squares
            ok2 = True
            from a5_model import verts
            for i in range(17):
                if i in removed:
                    continue
                V = verts(X, i)
                if V.min() < -1e-9 or (L - V).max() < -1e-9 or (V > L + 1e-9).any():
                    ok2 = False
            wp2 = 1e9
            for i in range(17):
                for j in range(i + 1, 17):
                    if i in removed or j in removed:
                        continue
                    if np.linalg.norm(X[i, :2] - X[j, :2]) > 1.5:
                        continue
                    wp2 = min(wp2, pair_best(X, i, j)[0])
            ok = ok2 and wp2 >= -1e-9
            wp = wp2
        z = chart_z(X)
        out.append(dict(run=r, L_minus_U=float(L - U), genuine=bool(ok), worst_pair=float(wp),
                        delta=float(np.abs(z).max()), success=bool(res.success), msg=str(res.message)[:60]))
    return out


def mode_dir(delta, rho_box, seed, js=None):
    rng = np.random.default_rng(seed)
    out = []
    js = range(39) if js is None else js
    for j in js:
        for s in (+1, -1):
            best = None
            for rep in range(2):
                v0 = random_start(rng, delta * 0.5)
                ci = CORE[j // 3]; comp = j % 3
                v0[3 * ci + comp] = E1[ci, comp] + s * delta
                v, res = solve(v0, delta, objL, gradL, fix=(j, s * delta), rng=rng, slack=0.0)
                X, L = unpack(v)
                ok, wp, ww = check_packing(X, L, tol=1e-9)
                z = chart_z(X)
                rec = dict(j=j, sq=ci, comp=['x', 'y', 'th'][comp], sign=s, delta=delta,
                           L_minus_U=float(L - U), ratio=float((L - U) / np.abs(z).max()),
                           dz=float(np.abs(z).max()), genuine=bool(ok), worst_pair=float(wp), worst_wall=float(ww))
                if ok and (best is None or rec['ratio'] < best['ratio']):
                    best = rec
            if best is None:
                best = rec
            out.append(best)
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    t0 = time.time()
    if mode == 'fixed':
        n, rho, seed = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
        big = len(sys.argv) > 5 and sys.argv[5] == 'big'
        out = mode_fixed(n, rho, seed, big=big)
        fn = f'break_fixed_rho{rho}_s{seed}{"_big" if big else ""}.json'
    elif mode == 'power':
        n, rho, seed, rm = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        out = mode_fixed(n, rho, seed, removed=(rm,))
        fn = f'power_remove{rm}_rho{rho}_s{seed}.json'
    elif mode == 'dir':
        delta, seed = float(sys.argv[2]), int(sys.argv[3])
        out = mode_dir(delta, delta, seed)
        fn = f'dir_delta{delta}_s{seed}.json'
    json.dump(out, open(fn, 'w'), indent=1)
    gen = [o for o in out if o.get('genuine')]
    print(mode, 'runs', len(out), 'genuine', len(gen), 'time %.1fs' % (time.time() - t0))
    if mode in ('fixed', 'power'):
        if gen:
            m = min(gen, key=lambda o: o['L_minus_U'])
            print('min L-U over genuine:', m)
    else:
        if gen:
            m = min(gen, key=lambda o: o['ratio'])
            print('min ratio (L-U)/delta over genuine:', m)
            bad = [o for o in gen if o['ratio'] <= 0.006741]
            print('violations of 0.006741:', len(bad))
    print('wrote', fn)
