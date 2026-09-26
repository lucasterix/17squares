# globfeas.py -- g8: how many window-survivors are GLOBALLY distance-feasible?
# Uniform survivors (rejection sampling against the proven forbidden family) are tested for the existence
# of 17 points, one in each closed tile, with pairwise distance >= 1 (tile units: >= 1/h).  A float
# optimiser (feas_float.maxmin) proposes points; a hit is rounded to dyadic rationals and checked EXACTLY
# (Fractions).  Exact hits give a certified lower bound on the fraction of survivors that NO test based
# on centre distances alone can kill (statistical extrapolation = FLOAT).
import sys, os, json, math, time
import numpy as np
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'src'))
from feas_float import maxmin
from minsets import exact_witness
from mc_check import d4

def main():
    files = sys.argv[1].split(','); h = Fr(sys.argv[2]); K = int(sys.argv[3]); seed = int(sys.argv[4]); out = sys.argv[5]
    n, N = 6, 17
    shapes = []
    for f in files:
        shapes += [[tuple(c) for c in r['cells']] for r in json.load(open(f))['minimal']]
    rows = []
    for sh in shapes:
        for T in d4(sh):
            wa = max(a for a, b in T) + 1; hb = max(b for a, b in T) + 1
            for oa in range(n - wa + 1):
                for ob in range(n - hb + 1):
                    v = np.zeros(n * n, np.float32)
                    for a, b in T:
                        v[(a + oa) * n + (b + ob)] = 1
                    rows.append(v)
    Mm = np.unique(np.array(rows), axis=0); sizes = Mm.sum(1)
    rng = np.random.default_rng(seed)
    surv = []
    while len(surv) < K:
        X = np.zeros((5000, 36), np.float32)
        idx = np.argsort(rng.random((5000, 36)), axis=1)[:, :N]
        np.put_along_axis(X, idx, 1.0, axis=1)
        ok = ~((X @ Mm.T) == sizes[None, :]).any(1)
        for x in X[ok]:
            surv.append(sorted((int(i) // 6, int(i) % 6) for i in np.nonzero(x)[0]))
    surv = surv[:K]
    rho = float(1 / h)
    res = []
    t0 = time.time()
    for S in surv:
        t, P = maxmin(S, starts=6, seed=len(res))
        ex = None
        if P is not None and t >= rho * (1 + 1e-9):
            Q = exact_witness(S, h, P)
            ex = Q is not None
        res.append(dict(cells=S, maxmin=t, exact_feasible=bool(ex)))
    nfe = sum(r['exact_feasible'] for r in res)
    summ = dict(K=K, exact_feasible=nfe, frac=nfe / K, rho=rho,
                maxmin_quantiles=[float(np.quantile([r['maxmin'] for r in res], q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)],
                time_s=round(time.time() - t0, 1))
    json.dump(dict(summary=summ, samples=res), open(out, 'w'))
    print(json.dumps(summ))

if __name__ == '__main__':
    main()
