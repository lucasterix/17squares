# resolve T3b: z-score distribution of the Knuth N-dive mean on the 6 synthetic trees of T3T4
import sys, math, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
import numpy as np
from test_engine import random_tree, exact_knuth_mean
from estimator import build_children, knuth_estimates, _knuth_many
t0 = time.process_time()
rng = np.random.default_rng(3)
allz = []
for t in range(6):
    par = random_tree(rng, nmax=400, maxdepth=8, choices=(1, 2, 2, 3))
    deg, ptr, ch = build_children(par)
    exact = len(par)
    em, em2 = exact_knuth_mean(deg, ptr, ch, second=True)
    sd1 = math.sqrt(em2 - em * em)
    # (a) the T3b configuration itself
    est = knuth_estimates(deg, ptr, ch, 20000, 10, seed=11 + t)
    zT = (est.mean() - exact) / (sd1 / math.sqrt(2e5))
    # (b) 200 independent 2e4-dive estimates with fresh seeds (numba MT)
    z = []
    for k in range(200):
        x = _knuth_many(deg, ptr, ch, 20000, 1000003 + 7 * k + 100000 * t).mean()
        z.append((x - exact) / (sd1 / math.sqrt(20000)))
    z = np.array(z); allz.append(z)
    # (c) numpy PCG64 sampler, 50 estimates
    zn = []
    for k in range(50):
        g = np.random.default_rng(555 + k + 1000 * t)
        s = 0.0
        for d in range(20000):
            v = 0; e = 1.0; pr = 1.0
            while deg[v] > 0:
                pr *= deg[v]; e += pr
                v = ch[ptr[v] + g.integers(deg[v])]
            s += e
        zn.append((s / 20000 - exact) / (sd1 / math.sqrt(20000)))
        if k >= 9: break
    print('tree %d size %d  T3b-config z=%.2f | numba 200 seeds: mean z %.3f sd %.3f min %.2f max %.2f #|z|>3 %d | numpy 10: mean z %.2f' % (
        t, exact, zT, z.mean(), z.std(ddof=1), z.min(), z.max(), int((np.abs(z) > 3).sum()), np.mean(zn)), flush=True)
Z = np.concatenate(allz)
print('pooled numba z: n=%d mean %.4f sd %.4f  (expect 0, 1; se of mean %.4f)' % (len(Z), Z.mean(), Z.std(ddof=1), 1 / math.sqrt(len(Z))))
print('cpu %.1f s' % (time.process_time() - t0))
