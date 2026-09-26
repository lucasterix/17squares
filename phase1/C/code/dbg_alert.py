import numpy as np
from engine import mbh_chain, minimize_E, FEAS
from core import efg, sep_min, normalize, bbox_side, pair_gaps
from polish import dilate
n = 17
rng = np.random.default_rng(5001)
r = mbh_chain(n, rng, 'uniform', 1.3 * np.sqrt(n) + 0.5, 40000, 800, dL=1e-5, stop_below=4.7072 - 1e-9)
X, L = r['X'], r['L']
G = np.zeros(3 * n)
print('L', L, 'E(X,L)', efg(X, n, L, 0, 1.0, G), 'sep_min(X,L)', sep_min(X, n, L), 'bbox', bbox_side(X, n))
for fac in (0, 1e-9, 1e-8, 1e-7):
    Z, Lz = dilate(X, n, 1 + fac)
    PG = pair_gaps(Z, n)
    t = Z[2*n:]; h = 0.5*(np.abs(np.cos(t)) + np.abs(np.sin(t)))
    print(fac, 'Lz', Lz, 'sep_min', sep_min(Z, n, Lz), 'min pair gap', PG[np.triu_indices(n, 1)].min(), 'min wall', min((Z[:n]-h).min(), (Z[n:2*n]-h).min(), (Lz - Z[:n]-h).min(), (Lz-Z[n:2*n]-h).min()))
import worker
for fac in (1e-9, 1e-8):
    print('strict', fac, worker.strict_float_feasible(X, n, fac)[0], worker.strict_float_feasible(X, n, fac)[2])
