import sys, time
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code')
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src')
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/code')
t0 = time.time()
from run_census import load_items
from cclib import normalize, verts
import turnbudget as TB
from engine import minimize_E, FEAS
from core import sep_min
print('imports', time.time() - t0, flush=True)
items = load_items(4.70)[:3]
rng = np.random.default_rng(1)
for it in items:
    P, L, w, h = normalize(np.array(it['P'], float)); n = len(P)
    Lp = L * 1.02
    X = np.concatenate([P[:, 0], P[:, 1], P[:, 2]]) * np.concatenate([np.full(2 * n, Lp / L), np.ones(n)])
    X[:2 * n] += rng.normal(0, 0.05, 2 * n)
    t = time.time(); f = minimize_E(X, n, Lp); print('minE', time.time() - t, f, sep_min(X, n, Lp), flush=True)
    Q = np.stack([X[:n], X[n:2 * n], X[2 * n:]], 1)
    for k in (0, 1, 2):
        t = time.time(); r = TB.budget_chain(Q, Lp, k); print(' k', k, time.time() - t, r['bound'] - Lp, r['converged'], flush=True)
