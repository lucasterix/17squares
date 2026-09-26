"""Type-completion search (FLOAT): can the h-word at block angle b be completed to a packing of 17 squares at side
L = F(b) + delta?  The 8 h-word squares are PINNED at a tight placement for side L (relative offsets copied from M2);
the other 9 squares start at random and are placed by overlap-energy minimisation (octagon energy of strand C, own copy
c_core.py) at fixed L with a small monotone basin hopping (perturb 1-2 squares, accept if the energy decreases).
Control: b = b_M2 must succeed (M2 exists).  A feasible completion at L < U - 1e-9 would trigger the ALERT rule (cannot
happen here since L > F(b) > V > U, but the check is kept).  Writes runs/h_complete.json.
usage: h_complete.py <nstarts> <nhops> [b_deg ...]"""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from c_core import efg, sep_min
from m2word import F_chain, D2R, U, LM2, BM2

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
n = 17
B = json.load(open(ME + '/data/basins_all.json'))
M2 = np.array([b for b in B if abs(b['L'] - LM2) < 1e-8][0]['sq'], float)
ROLE = dict(X=15, A1=3, A2=8, A3=0, Y=14, B=13, Z=12, W=11)
HW = list(ROLE.values())
OTHERS = [q for q in range(n) if q not in HW]


def offsets():
    b = BM2; u = np.array([math.cos(b), math.sin(b)]); v = np.array([-math.sin(b), math.cos(b)])
    z = M2[:, :2]
    return dict(yX_minus_yA1=z[15][1] - z[3][1], uB_minus_uA1=u @ (z[13] - z[3]), vA2=v @ (z[8] - z[3]), vA3=v @ (z[0] - z[8]))


OFF = offsets()


def pinned(b, L):
    c, s = math.cos(b), math.sin(b)
    u = np.array([c, s]); v = np.array([-s, c])
    P = {}
    P['W'] = np.array([L - 0.5, 0.5]); P['Z'] = np.array([L - 1.5, 0.5]); P['Y'] = np.array([L - 0.5, L - 0.5])
    vB = v @ P['Z'] + (c + s) / 2 + 0.5
    vA1 = vB + 1.0
    xA1 = 1.0 + (c + s) / 2
    # solve x = xA1, v.z = vA1  ->  z = (xA1, (vA1 + s xA1)/c)
    zA1 = np.array([xA1, (vA1 + s * xA1) / c]); P['A1'] = zA1
    uA1 = u @ zA1
    uB = uA1 + OFF['uB_minus_uA1']
    P['B'] = uB * u + vB * v
    P['A2'] = (uA1 + 1.0) * u + (vA1 + OFF['vA2']) * v
    P['A3'] = (uA1 + 2.0) * u + (vA1 + OFF['vA2'] + OFF['vA3']) * v
    P['X'] = np.array([0.5, zA1[1] + OFF['yX_minus_yA1']])
    X = np.zeros(3 * n)
    for r, q in ROLE.items():
        X[q], X[n + q] = P[r]
        X[2 * n + q] = b if r in ('A1', 'A2', 'A3', 'B') else 0.0
    return X


def energy_min(X, L, free_idx, iters=400):
    G = np.zeros(3 * n)

    def f(zf):
        Y = X.copy(); Y[free_idx] = zf
        E = efg(Y, n, L, 0, 0.0, G)
        return E, G[free_idx].copy()
    r = minimize(f, X[free_idx], jac=True, method='L-BFGS-B', options=dict(maxiter=iters, gtol=1e-14, ftol=1e-16))
    Y = X.copy(); Y[free_idx] = r.x
    return Y, float(r.fun)


def run(b, delta, nstarts, nhops, rng):
    L = F_chain(b) + delta
    X0 = pinned(b, L)
    free_idx = np.array([q for q in OTHERS] + [n + q for q in OTHERS] + [2 * n + q for q in OTHERS])
    X8 = np.concatenate([X0[HW], X0[[n + q for q in HW]], X0[[2 * n + q for q in HW]]])
    E_pin = efg(X8, 8, L, 0, 0.0, np.zeros(24))          # energy of the 8 pinned squares alone (0 = mutually disjoint, inside)
    best = math.inf; nfeas = 0; firstX = None
    for k in range(nstarts):
        X = X0.copy()
        for q in OTHERS:
            X[q] = rng.uniform(0.5, L - 0.5); X[n + q] = rng.uniform(0.5, L - 0.5); X[2 * n + q] = rng.uniform(0, math.pi / 2)
        X, E = energy_min(X, L, free_idx)
        for h in range(nhops):
            if E < 1e-20:
                break
            Y = X.copy()
            for q in rng.choice(OTHERS, size=rng.integers(1, 3), replace=False):
                if rng.random() < 0.5:
                    Y[q] = rng.uniform(0.5, L - 0.5); Y[n + q] = rng.uniform(0.5, L - 0.5)
                else:
                    Y[q] += rng.normal(0, 0.3); Y[n + q] += rng.normal(0, 0.3)
                Y[2 * n + q] = rng.uniform(0, math.pi / 2)
            Y, Ey = energy_min(Y, L, free_idx)
            if Ey < E:
                X, E = Y, Ey
        best = min(best, E)
        if E < 1e-20:
            nfeas += 1
            if firstX is None:
                firstX = X.tolist()
    return dict(b_deg=b / D2R, delta=delta, L=L, nstarts=nstarts, nhops=nhops, n_feasible=nfeas, best_energy=best,
                pinned_energy=float(E_pin), example=firstX)


if __name__ == '__main__':
    nst = int(sys.argv[1]); nh = int(sys.argv[2])
    bs = [float(x) for x in sys.argv[3:]] or [40.5007603, 38.0, 36.5746]
    rng = np.random.default_rng(12)
    out = []
    t0 = time.process_time()
    for bd in bs:
        for delta in (0.002, 0.004):
            r = run(bd * D2R, delta, nst, nh, rng)
            out.append(r)
            print('b=%.4f delta=%.3f L=%.6f: feasible completions %d/%d, best energy %.2e (pinned-only energy %.1e) cpu %.0f s' % (
                bd, delta, r['L'], r['n_feasible'], nst, r['best_energy'], r['pinned_energy'], time.process_time() - t0), flush=True)
            json.dump(out, open(ME + '/runs/h_complete.json', 'w'), indent=1)
