"""a3 FLOAT break search (own code; imports nothing from other agents).
Modes:
  side   : minimise L over genuine 17-square packings with every CORE square within chart distance rho of E1
           (non-core squares 2,4,9,13 free within wide bounds). A result with L < U - 1e-9 would contradict LOCAL-E1.
  row:<id>: minimise a chart-B' row (strut:8:3:16:1, strut:3:3:12:1, shelfmid:6) over genuine packings in
           [0, U + dLmax]^2 with core within rho. A value < -1e-9 would contradict the chart's validity (relaxation).
  growth : minimise (L - U) - kappa * delta with delta = |z_core|_inf >= delta_min (genuine packings); a value < 0
           with delta <= 1/125 and kappa = 0.006741 would contradict a2's side-growth statement (as transferred).
Every candidate is re-verified by an independent SAT/containment test (all 8 lines, all pairs, tolerance 1e-12).
Usage: breaksearch.py <mode> <rho> <nruns> <seed> [dLmax|kappa] [delta_min]
"""
import sys, json, time, math
import numpy as np
from scipy.optimize import minimize

E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
U = float(E1['U_float'].split()[0].strip('['))
X0 = np.array([s['float'][0] for s in E1['squares']]); Y0 = np.array([s['float'][1] for s in E1['squares']])
T0 = np.array([math.atan2(s['float'][3], s['float'][2]) for s in E1['squares']])
N = 17
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]; NONCORE = [2, 4, 9, 13]
EPS = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]], float) / 2
N0 = np.array([[1, 0], [0, 1], [-1, 0], [0, -1]], float)


def unpack(z):
    return z[0:N], z[N:2 * N], z[2 * N:3 * N], z[3 * N]


def verts(x, y, t):
    c, s = np.cos(t), np.sin(t)
    rx = EPS[None, :, 0] * c[:, None] - EPS[None, :, 1] * s[:, None]
    ry = EPS[None, :, 0] * s[:, None] + EPS[None, :, 1] * c[:, None]
    return x[:, None] + rx, y[:, None] + ry, rx, ry


def margin(x, y, t, o, m, q):
    c, s = math.cos(t[o]), math.sin(t[o])
    nx, ny = N0[m, 0] * c - N0[m, 1] * s, N0[m, 0] * s + N0[m, 1] * c
    PX, PY, _, _ = verts(x, y, t)
    return min(nx * (PX[q, k] - x[o]) + ny * (PY[q, k] - y[o]) - 0.5 for k in range(4))


def best_lines(x, y, t, i, j, tol=1e-9):
    cands = []
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            cands.append((margin(x, y, t, o, m, q), o, m, q))
    mx = max(c[0] for c in cands)
    return mx, [c for c in cands if c[0] >= mx - tol]


def genuine(x, y, t, L, tol=1e-12):
    PX, PY, _, _ = verts(x, y, t)
    if PX.min() < -tol or PY.min() < -tol or PX.max() > L + tol or PY.max() > L + tol:
        return False, 'wall'
    for i in range(N):
        for j in range(i + 1, N):
            mx, _ = best_lines(x, y, t, i, j)
            if mx < -tol:
                return False, 'pair %d %d %.3e' % (i, j, mx)
    return True, ''


def row_value(rid, x, y, t):
    p = rid.split(':')
    if p[0] == 'shelfmid':
        i = int(p[1]); return y[i] - math.cos(t[i]) / 2 - 1
    o, m, q, k = map(int, p[1:5]); cst = 1.5 if p[0] == 'strut' else 0.5
    c, s = math.cos(t[o]), math.sin(t[o])
    nx, ny = N0[m, 0] * c - N0[m, 1] * s, N0[m, 0] * s + N0[m, 1] * c
    PX, PY, _, _ = verts(x, y, t)
    return nx * (PX[q, k] - x[o]) + ny * (PY[q, k] - y[o]) - cst


def build(lines_by_pair, mode, extra):
    """constraint function + jacobian for SLSQP; variables z = (x[17], y[17], t[17], L[, delta])"""
    nv = 3 * N + 1 + (1 if mode == 'growth' else 0)
    plist = [(o, m, q) for (o, m, q) in lines_by_pair]

    def cons(z):
        x, y, t, L = unpack(z)
        PX, PY, rx, ry = verts(x, y, t)
        out = [PX.ravel(), PY.ravel(), (L - PX).ravel(), (L - PY).ravel()]
        for (o, m, q) in plist:
            c, s = math.cos(t[o]), math.sin(t[o])
            nx, ny = N0[m, 0] * c - N0[m, 1] * s, N0[m, 0] * s + N0[m, 1] * c
            out.append(nx * (PX[q] - x[o]) + ny * (PY[q] - y[o]) - 0.5)
        if mode == 'growth':
            d = z[3 * N + 1]
            for i in CORE:
                out.append(np.array([d - (x[i] - X0[i]), d + (x[i] - X0[i]), d - (y[i] - Y0[i]), d + (y[i] - Y0[i]), d - (t[i] - T0[i]), d + (t[i] - T0[i])]))
        return np.concatenate(out)

    def jac(z):
        x, y, t, L = unpack(z)
        PX, PY, rx, ry = verts(x, y, t)
        rows = []
        for which in range(4):
            for i in range(N):
                for k in range(4):
                    g = np.zeros(nv)
                    if which == 0: g[i] = 1; g[2 * N + i] = -ry[i, k]
                    elif which == 1: g[N + i] = 1; g[2 * N + i] = rx[i, k]
                    elif which == 2: g[3 * N] = 1; g[i] = -1; g[2 * N + i] = ry[i, k]
                    else: g[3 * N] = 1; g[N + i] = -1; g[2 * N + i] = -rx[i, k]
                    rows.append(g)
        for (o, m, q) in plist:
            c, s = math.cos(t[o]), math.sin(t[o])
            nx, ny = N0[m, 0] * c - N0[m, 1] * s, N0[m, 0] * s + N0[m, 1] * c
            for k in range(4):
                g = np.zeros(nv)
                g[q] += nx; g[N + q] += ny; g[o] -= nx; g[N + o] -= ny
                g[2 * N + q] += nx * (-ry[q, k]) + ny * rx[q, k]
                dx, dy = PX[q, k] - x[o], PY[q, k] - y[o]
                g[2 * N + o] += -ny * dx + nx * dy
                rows.append(g)
        if mode == 'growth':
            for i in CORE:
                for var, off in ((i, 0), (N + i, 1), (2 * N + i, 2)):
                    g1 = np.zeros(nv); g1[3 * N + 1] = 1; g1[var] = -1; rows.append(g1)
                    g2 = np.zeros(nv); g2[3 * N + 1] = 1; g2[var] = 1; rows.append(g2)
        return np.array(rows)
    return cons, jac, nv


def run(mode, rho, nruns, seed, extra, dmin):
    rng = np.random.default_rng(seed)
    best = None; results = []; t_start = time.time()
    for run_i in range(nruns):
        # random start: core within rho (uniform in box), non-core moved along their free directions a bit
        x, y, t = X0.copy(), Y0.copy(), T0.copy()
        amp = rho * rng.uniform(0.2, 1.0)
        for i in CORE:
            x[i] += rng.uniform(-amp, amp); y[i] += rng.uniform(-amp, amp); t[i] += rng.uniform(-amp, amp)
        for i in NONCORE:
            x[i] += rng.uniform(-0.01, 0.01); y[i] += rng.uniform(-0.01, 0.01); t[i] += rng.uniform(-0.02, 0.02)
        x[2] += rng.uniform(0, 0.1)  # square 2 slides +x
        L0 = U + 0.05
        # pairs within reach and their (random among near-best) separating line at the START (E1 lines if tight)
        plines = []
        for i in range(N):
            for j in range(i + 1, N):
                d0 = math.hypot(X0[i] - X0[j], Y0[i] - Y0[j])
                if d0 > 2.2: continue
                mx0, cand0 = best_lines(X0, Y0, T0, i, j)
                c = cand0[rng.integers(len(cand0))]
                plines.append((c[1], c[2], c[3]))
        cons, jac, nv = build(plines, mode, extra)
        lb = np.full(nv, -np.inf); ub = np.full(nv, np.inf)
        for i in range(N):
            r = rho if i in CORE else (0.35 if i != 9 else 0.35)
            ra = rho if i in CORE else 0.6
            lb[i], ub[i] = X0[i] - r, X0[i] + r; lb[N + i], ub[N + i] = Y0[i] - r, Y0[i] + r
            lb[2 * N + i], ub[2 * N + i] = T0[i] - ra, T0[i] + ra
        if mode == 'side':
            lb[3 * N], ub[3 * N] = U - 0.05, U + 0.2
            obj = lambda z: z[3 * N]
            grad = lambda z: np.eye(nv)[3 * N]
        elif mode == 'growth':
            kappa = extra
            lb[3 * N], ub[3 * N] = U - 0.05, U + 0.2
            lb[3 * N + 1], ub[3 * N + 1] = dmin, rho
            obj = lambda z: (z[3 * N] - U) - kappa * z[3 * N + 1]
            def grad(z):
                g = np.zeros(nv); g[3 * N] = 1; g[3 * N + 1] = -kappa; return g
        else:
            rid = mode[4:]
            lb[3 * N], ub[3 * N] = U - 0.05, U + extra
            def obj(z):
                xx, yy, tt, L = unpack(z); return row_value(rid, xx, yy, tt)
            def grad(z):
                g = np.zeros(nv); h = 1e-7
                for a in range(3 * N):
                    zp = z.copy(); zp[a] += h; zm = z.copy(); zm[a] -= h
                    g[a] = (obj(zp) - obj(zm)) / (2 * h)
                return g
        z0 = np.concatenate([x, y, t, [L0]] + ([[max(dmin, amp)]] if mode == 'growth' else []))
        z0 = np.clip(z0, lb, ub)
        try:
            res = minimize(obj, z0, jac=grad, method='SLSQP', bounds=list(zip(lb, ub)),
                           constraints=[dict(type='ineq', fun=cons, jac=jac)], options=dict(maxiter=500, ftol=1e-15))
        except Exception as e:
            results.append(dict(run=run_i, err=str(e))); continue
        z = res.x; xx, yy, tt, L = unpack(z)
        ok, why = genuine(xx, yy, tt, L)
        dcore = max(max(abs(xx[i] - X0[i]), abs(yy[i] - Y0[i]), abs(tt[i] - T0[i])) for i in CORE)
        rec = dict(run=run_i, success=bool(res.success), genuine=ok, why=why, obj=float(res.fun), L_minus_U=float(L - U), dcore=float(dcore))
        if mode.startswith('row:'):
            rec['row'] = row_value(mode[4:], xx, yy, tt)
        results.append(rec)
        if ok and (best is None or res.fun < best['obj']):
            best = dict(rec, z=z.tolist())
    return best, results, time.time() - t_start


if __name__ == '__main__':
    mode, rho, nruns, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    extra = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    dmin = float(sys.argv[6]) if len(sys.argv) > 6 else 1e-3
    best, results, dt = run(mode, rho, nruns, seed, extra, dmin)
    gen = [r for r in results if r.get('genuine')]
    summ = dict(mode=mode, rho=rho, nruns=nruns, seed=seed, extra=extra, dmin=dmin, time=dt, n_genuine=len(gen),
                min_obj_genuine=min((r['obj'] for r in gen), default=None),
                min_L_minus_U_genuine=min((r['L_minus_U'] for r in gen), default=None),
                max_dcore_genuine=max((r['dcore'] for r in gen), default=None))
    if mode.startswith('row:'):
        summ['min_row_genuine'] = min((r['row'] for r in gen), default=None)
    tag = mode.replace(':', '_') + '_rho%s_s%d' % (rho, seed)
    json.dump(dict(summary=summ, best=best, results=results), open('out/break_%s.json' % tag, 'w'))
    print(json.dumps(summ))
