"""rev-b1-b4 adversarial numerical tests (FLOAT) of
 (T37) b4 Theorem 3.7 (E1-word forcing): random + optimised six-square configurations with the exact angle pattern,
       (H1)-(H4) and pairwise disjointness; minimise  L(c+s) - (3+2c+3s)  (L = container side from containment).
 (T64) B1 Theorem 6.4: perturbations of E1's six chain squares within (rho, a) with 2 rho + a(|d|+1) < m; minimise the
       slack of inequality (ii) and maximise the largest non-chain relation gap (i) subject to disjointness+containment.
A violation (negative slack beyond 1e-9 at a configuration that meets the hypotheses) would refute the claim."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E
rng = np.random.default_rng(20260926)
H = np.array([(.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5)])


def verts(x, y, t):
    c, s = math.cos(t), math.sin(t)
    R = np.array([[c, -s], [s, c]])
    return np.array([x, y]) + H @ R.T


def om(a): return abs(math.cos(a)) + abs(math.sin(a))


def sat_gap(VA, VB, angs):
    """max over normals of separation gap (>=0 disjoint interiors)."""
    best = -1e9
    for t in angs:
        for k in range(4):
            n = np.array([math.cos(t + k * math.pi / 2), math.sin(t + k * math.pi / 2)])
            best = max(best, (VB @ n).min() - (VA @ n).max())
    return best


def gapdir(VA, VB, n):
    return (VB @ n).min() - (VA @ n).max()

# ------------------------------------------------------------------ T37
def t37_eval(theta, z):
    """z: dict k->(x,y); returns (feasible_hyp, slack)."""
    c, s = math.cos(theta), math.sin(theta)
    u = np.array([c, s]); v = np.array([-s, c]); rho = 0.5 * (1 + c + s)
    ang = {2: 0.0, 6: 0.0, 14: 0.0, 3: theta, 8: theta, 0: theta}
    V = {k: verts(z[k][0], z[k][1], ang[k]) for k in z}
    # containment: translate so min coords are 0 (walls), L = extent
    allv = np.vstack(list(V.values())); mn = allv.min(0); mx = allv.max(0)
    L = float(max(mx - mn))
    zz = {k: np.array(z[k]) - mn for k in z}
    d = lambda a, b: zz[b] - zz[a]
    D = d(2, 6); h1 = (abs(D[0]) < 1) and (D[1] > -1)
    D = d(6, 3); h2 = abs(D[0]) < rho and abs(D[1]) < rho and abs(v @ D) < rho and u @ D > -rho
    ok3 = True
    for a, b in ((3, 8), (8, 0)):
        D = d(a, b); ok3 &= abs(v @ D) < 1 and u @ D > -1
    D = d(0, 14); h4 = abs(D[0]) < rho and abs(D[1]) < rho and abs(v @ D) < rho and u @ D > -rho
    keys = list(z)
    disj = min(sat_gap(V[a], V[b], (ang[a], ang[b])) for i, a in enumerate(keys) for b in keys[i + 1:])
    hyp = h1 and h2 and ok3 and h4 and disj >= -1e-12
    return hyp, L * (c + s) - (3 + 2 * c + 3 * s), disj


def t37_random(N):
    viol, nhyp, mins = 0, 0, 1e9
    for _ in range(N):
        th = rng.uniform(0.02, math.pi / 2 - 0.02)
        c, s = math.cos(th), math.sin(th); u = np.array([c, s]); v = np.array([-s, c]); rho = 0.5 * (1 + c + s)
        z = {2: np.array([0.5 + rng.uniform(0, 0.3), 0.5 + rng.uniform(0, 0.3)])}
        z[6] = z[2] + np.array([rng.uniform(-0.99, 0.99), 1 + rng.uniform(0, 0.3)])
        z[3] = z[6] + rng.uniform(rho, rho + 0.3) * u + rng.uniform(-0.6, 0.6) * v
        z[8] = z[3] + rng.uniform(1, 1.3) * u + rng.uniform(-0.99, 0.99) * v
        z[0] = z[8] + rng.uniform(1, 1.3) * u + rng.uniform(-0.99, 0.99) * v
        z[14] = z[0] + rng.uniform(rho, rho + 0.3) * u + rng.uniform(-0.6, 0.6) * v
        hyp, sl, dj = t37_eval(th, z)
        if hyp:
            nhyp += 1; mins = min(mins, sl)
            if sl < -1e-9:
                viol += 1
    return dict(N=N, hyp_ok=nhyp, violations=viol, min_slack=mins)


def t37_opt(nstart):
    """minimise slack + penalties over (theta, 12 coords)."""
    best = (1e9, None); viol = 0
    for st in range(nstart):
        th0 = rng.uniform(0.1, 1.4)
        c, s = math.cos(th0), math.sin(th0); u = np.array([c, s]); v = np.array([-s, c]); rho = 0.5 * (1 + c + s)
        z2 = np.array([0.5, 0.5]); z6 = z2 + [rng.uniform(-.5, .5), 1.0]
        z3 = z6 + rho * u + rng.uniform(-.3, .3) * v; z8 = z3 + u + rng.uniform(-.5, .5) * v
        z0 = z8 + u + rng.uniform(-.5, .5) * v; z14 = z0 + rho * u + rng.uniform(-.3, .3) * v
        x0 = np.concatenate([[th0], z2, z6, z3, z8, z0, z14])

        def unpack(x):
            return x[0], {2: x[1:3], 6: x[3:5], 3: x[5:7], 8: x[7:9], 0: x[9:11], 14: x[11:13]}

        def f(x):
            th, z = unpack(x)
            if not (0.001 < th < math.pi / 2 - 0.001):
                return 10.0
            hyp, sl, dj = t37_eval(th, z)
            pen = 0.0 if hyp else 1.0 + max(0, -dj) * 100
            return sl + pen
        r = minimize(f, x0, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-10, fatol=1e-12))
        th, z = unpack(r.x); hyp, sl, dj = t37_eval(th, z)
        if hyp and sl < best[0]:
            best = (sl, math.degrees(th))
        if hyp and sl < -1e-9:
            viol += 1
    return dict(nstart=nstart, min_slack_feasible=best[0], theta_deg=best[1], violations=viol)

# ------------------------------------------------------------------ T64
SQ = E.SQ
Z0 = {k: np.array([float(SQ[k][0]), float(SQ[k][1])]) for k in (2, 6, 3, 8, 0, 14)}
F0 = {k: float(SQ[k][2]) for k in (2, 6, 3, 8, 0, 14)}
UE = float(E.L)


def S_stack(al, be, de, Dl, psi):
    c, s = math.cos(psi), math.sin(psi)
    return c / 2 * om(be) + s / 2 * om(al) + s * (om(al - de) + om(be - de)) / (2 * math.cos(de)) - s * Dl * math.tan(de) + 0.5 * om(be - psi)


def Tval(VA, VB, n):
    m = np.array([-n[1], n[0]])
    pa = VA @ m; pb = VB @ m
    return max(abs(pb.max() - pa.min()), abs(pb.min() - pa.max()))


def t64_eval(z, f):
    V = {k: verts(z[k][0], z[k][1], f[k]) for k in z}
    allv = np.vstack(list(V.values()))
    if allv[:, 0].min() < -1e-12 or allv[:, 1].min() < -1e-12:
        return None
    Lp = float(max(allv[:, 0].max(), allv[:, 1].max()))
    keys = list(z)
    disj = min(sat_gap(V[a], V[b], (f[a], f[b])) for i, a in enumerate(keys) for b in keys[i + 1:])
    if disj < -1e-12:
        return None
    psi = f[3]; c, s = math.cos(psi), math.sin(psi)
    e8 = f[8] - f[3]; e0 = f[0] - f[3]
    Sm = min(S_stack(f[2], f[6], de, z[2][0] - z[6][0], psi) for de in (f[2], f[6]))
    u8 = np.array([math.cos(f[8]), math.sin(f[8])]); u0 = np.array([math.cos(f[0]), math.sin(f[0])])
    loss = abs(math.sin(e8)) * Tval(V[3], V[8], u8)
    loss += max(abs(math.sin(e8)) * Tval(V[8], V[0], u8), abs(math.sin(e0)) * Tval(V[8], V[0], u0))
    loss += abs(math.sin(e0)) * Tval(V[0], V[14], u0)
    rhs = Sm + 1 + om(e8) + om(e0) + 0.5 * (c + s) * om(f[14]) + 0.5 * om(f[14] - psi) - loss
    slack = Lp * (c + s) - rhs
    # (i): largest non-chain relation gap per pair
    chain = {(2, 6): 'up', (6, 3): 3, (3, 8): None, (8, 0): None, (0, 14): 0}
    worst_nonchain = -1e9
    for (A, B), ch in chain.items():
        for owner in (A, B):
            for k in range(4):
                ang = f[owner] + k * math.pi / 2
                n = np.array([math.cos(ang), math.sin(ang)])
                g = gapdir(V[A], V[B], n)
                if ch == 'up':
                    is_ch = (k == 1)
                elif ch is None:
                    is_ch = (k == 0)
                else:
                    is_ch = (owner == ch and k == 0)
                if not is_ch:
                    worst_nonchain = max(worst_nonchain, g)
    return dict(slack=slack, Lp=Lp, worst_nonchain=worst_nonchain)


def t64_search(rho, a, nrand, nopt):
    res = dict(rho=rho, a_deg=math.degrees(a), nrand=nrand, nvalid=0, violations_ii=0, violations_i=0, min_slack=1e9, max_nonchain=-1e9)
    keys = (2, 6, 3, 8, 0, 14)

    def mk(x):
        z, f = {}, {}
        for i, k in enumerate(keys):
            dz = np.tanh(x[3 * i:3 * i + 2]) * rho / math.sqrt(2)
            z[k] = Z0[k] + dz; f[k] = F0[k] + math.tanh(x[3 * i + 2]) * a
        return z, f
    for _ in range(nrand):
        x = rng.normal(0, 1.5, 18)
        r = t64_eval(*mk(x))
        if r is None:
            continue
        res['nvalid'] += 1
        res['min_slack'] = min(res['min_slack'], r['slack']); res['max_nonchain'] = max(res['max_nonchain'], r['worst_nonchain'])
        res['violations_ii'] += r['slack'] < -1e-9; res['violations_i'] += r['worst_nonchain'] >= 0
    for st in range(nopt):
        for obj in ('slack', 'nonchain'):
            def fobj(x):
                r = t64_eval(*mk(x))
                if r is None:
                    return 10.0
                return r['slack'] if obj == 'slack' else -r['worst_nonchain']
            x0 = rng.normal(0, 1.0, 18)
            if fobj(x0) >= 10:
                x0 = np.zeros(18)
            r = minimize(fobj, x0, method='Nelder-Mead', options=dict(maxiter=2000, xatol=1e-9, fatol=1e-12))
            rr = t64_eval(*mk(r.x))
            if rr is not None:
                res['min_slack'] = min(res['min_slack'], rr['slack']); res['max_nonchain'] = max(res['max_nonchain'], rr['worst_nonchain'])
                res['violations_ii'] += rr['slack'] < -1e-9; res['violations_i'] += rr['worst_nonchain'] >= 0
    return res


if __name__ == '__main__':
    out = {}
    out['T37_random'] = t37_random(int(sys.argv[1]) if len(sys.argv) > 1 else 20000); print(out['T37_random'], flush=True)
    out['T37_opt'] = t37_opt(12); print(out['T37_opt'], flush=True)
    out['T64'] = []
    for rho, adeg in ((0.005, 1.14), (0.0, 1.389), (0.02, 0.393)):
        r = t64_search(rho, math.radians(adeg), 5000, 4); out['T64'].append(r); print(r, flush=True)
    # control beyond the radius: forcing (i) should fail somewhere
    r = t64_search(0.05, math.radians(3.0), 5000, 4); r['note'] = 'outside radius (control)'; out['T64'].append(r); print(r, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'adv_tests.json'), 'w'), indent=1, default=float)
