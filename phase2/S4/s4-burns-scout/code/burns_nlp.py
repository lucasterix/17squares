"""Full 17-square NLP around Burns (FLOAT), adapted from rev-b3/code/rev_full_nlp.py (own copy).
min L s.t. all vertices in [0,L]^2; each near pair separated by a line (angle, offset variables).
Options: freeze the angle of some squares (hypothesis violated by a prescribed relative rotation),
or start from a modified configuration (type violated) with all angles free.
Every endpoint is re-checked by an independent SAT overlap test; an endpoint with L < U - 1e-9 that passes
the SAT test triggers the ALERT rule."""
import sys, math, json, time
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import minimize

U = 4.675530093604550951634
LB = 4.67764829496513302
ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/ALERT_CANDIDATE_BELOW_U.md'


def burns_state():
    d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
    X = []
    for q in d['squares']:
        x, y, c, s = (float(Fr(q[k])) for k in ('x', 'y', 'cos', 'sin'))
        X.append([x, y, math.atan2(s, c)])
    return np.array(X), float(Fr(d['L']))


def verts(X):
    x, y, a = X[:, 0], X[:, 1], X[:, 2]
    ca, sa = np.cos(a), np.sin(a)
    V = []
    for e1_, e2_ in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        V.append(np.stack([x + (e1_*ca - e2_*sa)/2, y + (e1_*sa + e2_*ca)/2], -1))
    return np.stack(V, 1)


def sat_gap(Vi, Vj):
    best = -np.inf
    for V in (Vi, Vj):
        for k in range(2):
            e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
            pi, pj = Vi @ n, Vj @ n
            best = max(best, pj.min() - pi.max(), pi.min() - pj.max())
    return best


def check(X, L):
    V = verts(X)
    cont = min(V[..., 0].min(), V[..., 1].min(), L - V[..., 0].max(), L - V[..., 1].max())
    gmin, worst = np.inf, None
    for i in range(17):
        for j in range(i + 1, 17):
            g = sat_gap(V[i], V[j])
            if g < gmin: gmin, worst = g, (i, j)
    return cont, gmin, worst


def solve(X0, L0, frozen=(), maxiter=500, pairs_r=2.3, rel=()):
    V0 = verts(X0); C0 = X0[:, :2]
    pairs = [(i, j) for i in range(17) for j in range(i + 1, 17) if np.linalg.norm(C0[i] - C0[j]) < pairs_r]
    lines = []
    for (i, j) in pairs:
        best = (-np.inf, None, None)
        for V in (V0[i], V0[j]):
            for k in range(2):
                e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
                for sgn in (1, -1):
                    nn = sgn*n; gap = (V0[j] @ nn).min() - (V0[i] @ nn).max()
                    if gap > best[0]: best = (gap, nn, ((V0[j] @ nn).min() + (V0[i] @ nn).max())/2)
        lines.append((math.atan2(best[1][1], best[1][0]), best[2]))
    npair = len(pairs); I = np.array([p[0] for p in pairs]); J = np.array([p[1] for p in pairs])
    def unpack(z):
        return z[:51].reshape(17, 3), z[51], z[52:].reshape(npair, 2)
    def cons(z):
        X, L, ln = unpack(z)
        V = verts(X)
        c1 = np.concatenate([V.ravel(), (L - V).ravel()])
        n = np.stack([np.cos(ln[:, 0]), np.sin(ln[:, 0])], -1)
        pi = np.einsum('pkd,pd->pk', V[I], n); pj = np.einsum('pkd,pd->pk', V[J], n)
        return np.concatenate([c1, (ln[:, 1:2] - pi).ravel(), (pj - ln[:, 1:2]).ravel()])
    z0 = np.concatenate([X0.ravel(), [L0], np.array(lines).ravel()])
    bounds = [(None, None)]*len(z0)
    for q in frozen:
        bounds[3*q + 2] = (X0[q, 2], X0[q, 2])
    cl = [dict(type='ineq', fun=cons)]
    for (q, ref, dlt) in rel:      # relative angle constraint phi_q - phi_ref = dlt (radians)
        cl.append(dict(type='eq', fun=(lambda z, q=q, ref=ref, dlt=dlt: np.array([z[3*q + 2] - z[3*ref + 2] - dlt]))))
    r = minimize(lambda z: z[51], z0, jac=lambda z: np.eye(len(z))[51], bounds=bounds,
                 constraints=cl, method='SLSQP',
                 options=dict(maxiter=maxiter, ftol=1e-14))
    X, L, ln = unpack(r.x)
    return X, L, r


def run(X, L, frozen=(), rounds=4, tag='', rel=()):
    t0 = time.time()
    hist = []
    for it in range(rounds):
        X, L, r = solve(X, L, frozen, rel=rel)
        cont, gmin, worst = check(X, L)
        hist.append(dict(L=float(L), cont=float(cont), gmin=float(gmin), success=bool(r.success)))
        if gmin < -1e-9 or cont < -1e-9:
            L += 1e-4
            continue
        if it >= 1 and abs(hist[-1]['L'] - hist[-2]['L']) < 1e-11:
            break
    cont, gmin, worst = check(X, L)
    feasible = (gmin >= -1e-9 and cont >= -1e-9)
    if feasible and L < U - 1e-9:
        with open(ALERT, 'a') as fh:
            fh.write('# ALERT candidate below U from p2-s4-burns-scout (%s)\nL=%r\nX=%r\ncheck: cont=%g gmin=%g\n' %
                     (tag, float(L), X.tolist(), cont, gmin))
        print("!!! ALERT: feasible L < U - 1e-9 (%s) L=%.12f" % (tag, L), flush=True)
    return X, L, dict(hist=hist, cont=float(cont), gmin=float(gmin), worst=worst, feasible=bool(feasible),
                      secs=time.time() - t0)


if __name__ == "__main__":
    X, L = burns_state()
    print("Burns start check:", check(X, L))
    X1, L1, info = run(X.copy(), L + 1e-7, tag='baseline')
    print("baseline: L=%.12f  L-LB=%+.2e  feasible=%s  %.1fs" % (L1, L1 - LB, info['feasible'], info['secs']))
