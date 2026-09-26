import numpy as np, time
from core import efg, lbfgs, sep_min, normalize
rng = np.random.default_rng(1)
n = 17; L = 4.8
for withL in (0, 1):
    X = np.concatenate([rng.uniform(0.3, L-0.3, 2*n), rng.uniform(0, np.pi/2, n)])
    if withL: X = np.concatenate([X, [L]])
    G = np.zeros_like(X); f = efg(X, n, L, withL, 7.0, G)
    Gn = np.zeros_like(X); eps = 1e-7; errs = []
    for k in range(len(X)):
        Xp = X.copy(); Xp[k] += eps; Xm = X.copy(); Xm[k] -= eps
        fd = (efg(Xp, n, L, withL, 7.0, Gn) - efg(Xm, n, L, withL, 7.0, Gn)) / (2*eps)
        errs.append(abs(fd - G[k]) / (1 + abs(G[k])))
    print('withL', withL, 'f', f, 'max rel grad err', max(errs))
# speed
X = np.concatenate([rng.uniform(0.3, L-0.3, 2*n), rng.uniform(0, np.pi/2, n)])
G = np.zeros_like(X)
t0 = time.time()
for _ in range(100000): efg(X, n, L, 0, 1.0, G)
print('efg us', (time.time()-t0)/100000*1e6)
t0 = time.time(); nit = 0
for s in range(200):
    X = np.concatenate([rng.uniform(0.3, L-0.3, 2*n), rng.uniform(0, np.pi/2, n)])
    f, it = lbfgs(X, n, 5.2, 0, 1.0, 5000, 1e-22, 8); nit += it
print('lbfgs per min ms', (time.time()-t0)/200*1e3, 'avg it', nit/200, 'last f', f, 'sep', sep_min(X, n, 5.2))
