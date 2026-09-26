"""a3 FLOAT break search, part 2 (own code). Reuses breaksearch.py (own) for geometry.
growth2 <delta0> <nruns> <seed> <kappa> : fix one random core coordinate at +-delta0, others within delta0, minimise L
    over genuine packings; report min (L-U)/delta0. A value < kappa would contradict side growth L-U > kappa*delta.
sep <rho> <nruns> <seed> [Lplus] : for every (pair, non-E1-tight line) of the 15 core contact pairs and the 5 slot pairs
    with E1 margin > -0.2, maximise the line's margin s over genuine packings in [0,U+Lplus]^2, core within rho.
    s >= 0 would contradict SAT-branch validity (A4 Lemma 6.1 / 6.2).
"""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize
import breaksearch as B

N = B.N; X0, Y0, T0, U = B.X0, B.Y0, B.T0, B.U
FORCE = None
CORE, NONCORE = B.CORE, B.NONCORE


def base_lines(rng):
    pl = []
    for i in range(N):
        for j in range(i + 1, N):
            if math.hypot(X0[i] - X0[j], Y0[i] - Y0[j]) > 2.2: continue
            mx0, cand0 = B.best_lines(X0, Y0, T0, i, j)
            c = cand0[rng.integers(len(cand0))]
            pl.append((c[1], c[2], c[3]))
    return pl


def bounds(rho, nv, Lplus):
    lb = np.full(nv, -np.inf); ub = np.full(nv, np.inf)
    for i in range(N):
        r = rho if i in CORE else 0.35
        ra = rho if i in CORE else 0.6
        lb[i], ub[i] = X0[i] - r, X0[i] + r; lb[N + i], ub[N + i] = Y0[i] - r, Y0[i] + r
        lb[2 * N + i], ub[2 * N + i] = T0[i] - ra, T0[i] + ra
    lb[3 * N], ub[3 * N] = U - 0.05, U + Lplus
    return lb, ub


def start(rng, amp):
    x, y, t = X0.copy(), Y0.copy(), T0.copy()
    for i in CORE:
        x[i] += rng.uniform(-amp, amp); y[i] += rng.uniform(-amp, amp); t[i] += rng.uniform(-amp, amp)
    for i in NONCORE:
        x[i] += rng.uniform(-0.01, 0.01); y[i] += rng.uniform(-0.01, 0.01); t[i] += rng.uniform(-0.02, 0.02)
    x[2] += rng.uniform(0, 0.1)
    return x, y, t


def growth2(d0, nruns, seed, kappa):
    rng = np.random.default_rng(seed); res_all = []; best = None
    for run in range(nruns):
        pl = base_lines(rng)
        cons, jac, nv = B.build(pl, 'side', 0)
        lb, ub = bounds(d0, nv, 0.2)
        a = CORE[rng.integers(len(CORE))]; comp = rng.integers(3); s = 1 if rng.random() < 0.5 else -1
        if FORCE is not None: a, comp, s = FORCE
        var = [a, N + a, 2 * N + a][comp]; base = [X0, Y0, T0][comp][a]
        lb[var] = ub[var] = base + s * d0
        x, y, t = start(rng, d0)
        z0 = np.clip(np.concatenate([x, y, t, [U + 0.05]]), lb, ub)
        try:
            r = minimize(lambda z: z[3 * N], z0, jac=lambda z: np.eye(nv)[3 * N], method='SLSQP', bounds=list(zip(lb, ub)),
                         constraints=[dict(type='ineq', fun=cons, jac=jac)], options=dict(maxiter=500, ftol=1e-15))
        except Exception as e:
            continue
        xx, yy, tt, L = B.unpack(r.x); ok, why = B.genuine(xx, yy, tt, L)
        dcore = max(max(abs(xx[i] - X0[i]), abs(yy[i] - Y0[i]), abs(tt[i] - T0[i])) for i in CORE)
        rec = dict(run=run, var=['x', 'y', 't'][comp] + str(a), sign=s, genuine=ok, L_minus_U=float(L - U), dcore=float(dcore), ratio=float((L - U) / dcore) if dcore > 0 else None)
        res_all.append(rec)
        if ok and (best is None or rec['ratio'] < best['ratio']):
            best = dict(rec, z=r.x.tolist())
    gen = [r for r in res_all if r['genuine'] and r['ratio'] is not None]
    summ = dict(mode='growth2', delta0=d0, kappa=kappa, nruns=nruns, n_genuine=len(gen), min_ratio=min((r['ratio'] for r in gen), default=None),
                below_kappa=sum(1 for r in gen if r['ratio'] < kappa), min_dcore=min((r['dcore'] for r in gen), default=None))
    return summ, best, res_all


def sep(rho, nruns, seed, Lplus):
    rng = np.random.default_rng(seed)
    pairs = [(0, 5), (0, 8), (3, 8), (11, 12), (11, 16), (12, 16), (0, 10), (0, 14), (1, 7), (3, 6), (3, 15), (5, 16), (7, 8), (7, 10), (7, 15),
             (2, 6), (3, 13), (12, 13), (4, 8), (4, 16)]
    targets = []
    for (i, j) in pairs:
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                g = B.margin(X0, Y0, T0, o, m, q)
                if -0.2 < g < -1e-9:
                    targets.append((i, j, o, m, q, g))
    out = []
    for (i, j, o, m, q, g0) in targets:
        best = -1e9; best_rel = -1e9
        for run in range(nruns):
            pl = [l for l in base_lines(rng) if not ({l[0], l[2]} == {i, j})]
            cons0, jac0, nv0 = B.build(pl, 'side', 0)
            nv = nv0 + 1
            def cons(z, cons0=cons0, o=o, m=m, q=q):
                x, y, t, L = B.unpack(z[:nv0]); s = z[nv0]
                c, sn = math.cos(t[o]), math.sin(t[o]); nx, ny = B.N0[m, 0] * c - B.N0[m, 1] * sn, B.N0[m, 0] * sn + B.N0[m, 1] * c
                PX, PY, _, _ = B.verts(x, y, t)
                extra = nx * (PX[q] - x[o]) + ny * (PY[q] - y[o]) - 0.5 - s
                return np.concatenate([cons0(z[:nv0]), extra])
            lb0, ub0 = bounds(rho, nv0, Lplus)
            lb = np.concatenate([lb0, [-1.0]]); ub = np.concatenate([ub0, [1.0]])
            x, y, t = start(rng, rho)
            z0 = np.clip(np.concatenate([x, y, t, [U], [g0]]), lb, ub)
            # the pair (i,j) itself must stay interior-disjoint: it is, iff SOME line separates; we require the target
            # line itself to separate with margin s (so s >= 0 means genuine separation by that line)
            try:
                r = minimize(lambda z: -z[nv0], z0, method='SLSQP', bounds=list(zip(lb, ub)),
                             constraints=[dict(type='ineq', fun=cons)], options=dict(maxiter=300, ftol=1e-12))
            except Exception:
                continue
            xx, yy, tt, L = B.unpack(r.x[:nv0]); ok, why = B.genuine(xx, yy, tt, L, tol=1e-9)
            if max(0.0, -float(np.min(cons(r.x)))) < 1e-9: best_rel = max(best_rel, float(r.x[nv0]))
            dcore = max(max(abs(xx[k] - X0[k]), abs(yy[k] - Y0[k]), abs(tt[k] - T0[k])) for k in CORE)
            sv = B.margin(xx, yy, tt, o, m, q)
            if ok and dcore <= rho + 1e-12 and sv > best:
                best = sv
        out.append(dict(pair=[i, j], line=[o, m], other=q, g_E1=g0, max_margin_genuine=best, max_margin_relaxed_feasible=best_rel))
        print(json.dumps(out[-1]), flush=True)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'extreme':  # maximise sign*variable of a non-core square over genuine packings, core within rho, L<=U+Lplus
        rho, nruns, seed, Lplus, var, sgn = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6], int(sys.argv[7])
        rng = np.random.default_rng(seed); comp = {'x': 0, 'y': 1, 't': 2}[var[0]]; sq = int(var[1:]); idx = comp * N + sq
        best = None; allv = []
        for run in range(nruns):
            pl = base_lines(rng); cons, jac, nv = B.build(pl, 'side', 0); lb, ub = bounds(rho, nv, Lplus)
            x, y, t = start(rng, rho); z0 = np.clip(np.concatenate([x, y, t, [U]]), lb, ub)
            g = np.zeros(nv); g[idx] = -sgn
            try:
                r = minimize(lambda z: -sgn * z[idx], z0, jac=lambda z: g, method='SLSQP', bounds=list(zip(lb, ub)),
                             constraints=[dict(type='ineq', fun=cons, jac=jac)], options=dict(maxiter=500, ftol=1e-14))
            except Exception:
                continue
            xx, yy, tt, L = B.unpack(r.x); ok, why = B.genuine(xx, yy, tt, L, tol=1e-10)
            dcore = max(max(abs(xx[k] - X0[k]), abs(yy[k] - Y0[k]), abs(tt[k] - T0[k])) for k in CORE)
            if ok and dcore <= rho + 1e-12 and L <= U + Lplus + 1e-12:
                val = float(r.x[idx]); allv.append(val)
                if best is None or sgn * val > sgn * best: best = val
        v0 = [X0, Y0, T0][comp][sq]
        print(json.dumps(dict(mode='extreme', var=var, sign=sgn, rho=rho, Lplus=Lplus, n_genuine=len(allv), extreme=best, E1_value=float(v0),
                              extreme_minus_E1=(best - v0) if best is not None else None, extreme_deg=(math.degrees(best) if comp == 2 and best is not None else None))))
        sys.exit(0)
    if mode == 'growth3':  # targeted: weakest first-order face t7+ (and x/y of 7), fixed coordinate
        d0, nruns, seed, kappa = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        comp = {'x': 0, 'y': 1, 't': 2}[sys.argv[6][0]]; sq = int(sys.argv[6][1:]); sgn = int(sys.argv[7])
        FORCE = (sq, comp, sgn)
        summ, best, res = growth2(d0, nruns, seed, kappa); summ['forced'] = sys.argv[6] + ('+' if sgn > 0 else '-')
        json.dump(dict(summary=summ, best=best, results=res), open('out/break_growth3_%s%s_d%s_s%d.json' % (sys.argv[6], sgn, d0, seed), 'w'))
        print(json.dumps(summ)); sys.exit(0)
    if mode == 'growth2':
        d0, nruns, seed, kappa = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        summ, best, res = growth2(d0, nruns, seed, kappa)
        json.dump(dict(summary=summ, best=best, results=res), open('out/break_growth2_d%s_s%d.json' % (d0, seed), 'w'))
        print(json.dumps(summ))
    else:
        rho, nruns, seed, Lplus = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        out = sep(rho, nruns, seed, Lplus)
        json.dump(out, open('out/break_sep_rho%s_s%d.json' % (rho, seed), 'w'))
        print('max over targets of max margin:', max(o['max_margin_genuine'] for o in out))
