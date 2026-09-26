"""Random feasible packings at a relaxed container side (FLOAT sampler, NOT uniform): random start, energy
minimisation at fixed L (exact octagon depth), short energy basin hopping if needed.  Used as a proxy population for
'share of configuration space removed' (fraction of feasible loose packings violating each lemma).
Usage: sample_feasible.py L K OUT.jsonl SEED"""
import sys, json, time, math
import numpy as np
from engine_g3 import Ctx, minimize_E, emb_at, container_feasible
N = 17
L = float(sys.argv[1]); K = int(sys.argv[2]); out = open(sys.argv[3], 'a'); rng = np.random.default_rng(int(sys.argv[4]))
ctx = Ctx(N)
t0 = time.process_time()
got = 0
for k in range(K):
    X = np.concatenate([rng.uniform(0.5, L - 0.5, N), rng.uniform(0.5, L - 0.5, N), rng.uniform(0, math.pi / 2, N)])
    f = minimize_E(X, ctx, L, maxiter=3000)
    if f > 1e-20:
        X, f = emb_at(X, ctx, L, rng, 150, 40, maxiter=1500)
    if f <= 1e-20 and container_feasible(X, L, tol=1e-10):
        out.write(json.dumps(dict(L=L, X=[float(v) for v in X])) + '\n')
        got += 1
out.flush()
print('L=%.3f tried %d feasible %d cpu %.1fs' % (L, K, got, time.process_time() - t0))
