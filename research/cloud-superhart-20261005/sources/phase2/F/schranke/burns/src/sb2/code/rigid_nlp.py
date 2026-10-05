"""FLOAT: local min of L for a sub-packing of Burns (subset S), options fixed per pair (choice per parallel pair),
positions+angles free within a trust box around Burns. Upper bounds on the local min only (FLOAT)."""
import sys, math, itertools, json
import numpy as np
from scipy.optimize import minimize
import bgeom as g

def setup(P, L, S, tol=0.35):
    pairs = []
    for a, b in itertools.combinations(S, 2):
        m = g.best_options(P, a, b)
        if m[0][0] < tol:
            top = [(p, k) for mm, p, k in m if mm > m[0][0] - 1e-6]
            pairs.append((a, b, top))
    return pairs

def run(P, L, S, choice, box_p=0.1, box_a=0.1, seed=0, nstart=4, tol=0.35):
    S = list(S); idx = {s: t for t, s in enumerate(S)}
    pairs = setup(P, L, S, tol)
    x0 = np.array([v for s in S for v in P[s]] + [L])
    lo = x0 - np.array([box_p, box_p, box_a] * len(S) + [1.0]); hi = x0 + np.array([box_p, box_p, box_a] * len(S) + [1.0])
    def unpack(x):
        Q = {s: tuple(x[3 * idx[s]:3 * idx[s] + 3]) for s in S}; return Q, x[-1]
    cons = []
    for s in S:
        def wall(x, s=s):
            Q, LL = unpack(x); V = g.verts(*Q[s]); return np.array([V[:, 0].min(), LL - V[:, 0].max(), V[:, 1].min(), LL - V[:, 1].max()])
        cons.append({'type': 'ineq', 'fun': wall})
    for (a, b, top) in pairs:
        p, k = top[0] if len(top) == 1 else top[choice.get((a, b), 0) % len(top)]
        def sep(x, a=a, b=b, p=p, k=k):
            Q, LL = unpack(x)
            if p == 0:
                n = g.normal(Q[a][2], k); V = g.verts(*Q[b]); c = np.array(Q[a][:2])
            else:
                n = g.normal(Q[b][2], k); V = g.verts(*Q[a]); c = np.array(Q[b][:2])
            return (V - c) @ n - 0.5
        cons.append({'type': 'ineq', 'fun': sep})
    rng = np.random.default_rng(seed); best = None
    for st in range(nstart):
        xs = x0.copy()
        if st:
            xs[:-1] += rng.uniform(-1, 1, len(xs) - 1) * np.array([box_p, box_p, box_a] * len(S)) * 0.3
            xs[-1] += 0.02
        r = minimize(lambda x: x[-1], xs, jac=lambda x: np.eye(len(x))[-1], constraints=cons, bounds=list(zip(lo, hi)),
                     method='SLSQP', options={'maxiter': 500, 'ftol': 1e-12})
        if r.success or True:
            viol = min(min(np.min(c['fun'](r.x)) for c in cons), 0)
            if viol > -1e-8 and (best is None or r.x[-1] < best[0]):
                best = (r.x[-1], r.x.copy(), st)
    return best, pairs

if __name__ == '__main__':
    P, L = g.load_basin_burns(0)
    sets = {'core8': [0, 3, 4, 11, 12, 13, 14, 15], 'all17': list(range(17))}
    for name, S in sets.items():
        pairs = setup(P, L, S)
        par = [(a, b) for a, b, top in pairs if len(top) > 1]
        for bits in itertools.product((0, 1), repeat=min(len(par), 4)):
            choice = {pp: bb for pp, bb in zip(par, bits)}
            best, _ = run(P, L, S, choice, 0.08, 0.06, nstart=3)
            print(name, 'choice', bits, 'minL-LB', None if best is None else best[0] - L, flush=True)
