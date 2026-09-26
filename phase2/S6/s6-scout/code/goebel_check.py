"""FLOAT check of Goebel-type 4-point lemmas used in the proposed FULL-RING route.
For a unit square Q(c,t) in [0,s]^2 define out(P) = max(|u.(P-c)|,|w.(P-c)|) - 1/2 (>0: P outside, <0: P interior).
We maximise m(Q) = min_P out(P) over all squares in the container by a dense grid + local refinement.
Closed lemma: max m <= 0.  Strict lemma with outward-moved points P_eta: max m < 0 (margin reported)."""
import numpy as np, sys, math
from scipy.optimize import minimize

def pts(s, eta):
    a, b = 1 - eta, s - 1 + eta
    return np.array([(a, a), (b, a), (a, b), (b, b)])

def m_of(z, s, P):
    x, y, t = z
    u = np.array([math.cos(t), math.sin(t)]); w = np.array([-math.sin(t), math.cos(t)])
    d = P - np.array([x, y])
    return float(np.min(np.maximum(np.abs(d @ u), np.abs(d @ w)) - 0.5))

def feasible(z, s):
    x, y, t = z
    h = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
    return h <= x <= s - h and h <= y <= s - h

def scan(s, eta, ng=61, nt=91):
    P = pts(s, eta)
    best = -9; bz = None
    ts = np.linspace(0, math.pi / 2, nt)
    for t in ts:
        h = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
        xs = np.linspace(h, s - h, ng)
        X, Y = np.meshgrid(xs, xs)
        c = np.stack([X.ravel(), Y.ravel()], 1)
        u = np.array([math.cos(t), math.sin(t)]); w = np.array([-math.sin(t), math.cos(t)])
        vals = np.full(len(c), 9.0)
        for p in P:
            d = p[None, :] - c
            vals = np.minimum(vals, np.maximum(np.abs(d @ u), np.abs(d @ w)) - 0.5)
        k = int(np.argmax(vals))
        if vals[k] > best:
            best = float(vals[k]); bz = (c[k, 0], c[k, 1], t)
    # local refinement (penalised)
    def f(z):
        x, y, t = z
        h = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
        pen = max(0, h - x) + max(0, x - (s - h)) + max(0, h - y) + max(0, y - (s - h))
        return -(m_of(z, s, P)) + 100 * pen
    r = minimize(f, np.array(bz), method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-12, maxiter=4000))
    zr = r.x
    if feasible(zr, s):
        best = max(best, m_of(zr, s, P))
    return best, bz

for s, eta in [(2.7, 0.0), (2.6756, 0.0), (2.6756, 0.005), (2.6756, 0.01), (2.6756, 0.015), (2.7071, 0.0), (2.72, 0.0)]:
    b, z = scan(s, eta)
    print('s=%.4f eta=%.3f  max_Q min_P out = %+.6f  at %s' % (s, eta, b, np.round(z, 4)))
