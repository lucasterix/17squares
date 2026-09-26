"""Rattler census (FLOAT, local): for each distinct catalogued level L0 <= Lmax, at container side L0+eps, for
each square i (others free to adjust by energy minimisation, i.e. the whole packing may relax), the largest unsigned
tilt t such that a feasible packing with tau_i >= t exists near the basin (bisection on t; local search only).
Squares reaching t >= 20 deg are 'free'.  Output runs/rattler_census.jsonl"""
import json, math, sys, time
import numpy as np
from engine_g3 import Ctx, minimize_E, container_feasible, tilts_deg
from core_s6 import normalize
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
N = 17
U = 4.675530093604551
Lmax = float(sys.argv[1]) if len(sys.argv) > 1 else U + 0.012
eps = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-6
rng = np.random.default_rng(5)
seen = {}
for l in open(WS + '/phase1/C/catalogue.jsonl'):
    r = json.loads(l)
    lv = round(r['L'], 6)
    if r['L'] <= Lmax and lv not in seen:
        seen[lv] = r
out = open('../runs/rattler_census.jsonl', 'a')
for lv in sorted(seen):
    r = seen[lv]
    t0 = time.process_time()
    X0, L0 = normalize(np.array(r['X']), N)
    Lt = L0 + eps
    X = X0.copy()
    X[:2 * N] *= Lt / L0
    tau = tilts_deg(X)
    res = []
    for i in range(N):
        lo, hi = tau[i], 45.0
        if lo > 44.9:
            res.append(round(lo, 2))
            continue
        for it in range(10):
            tt = 0.5 * (lo + hi)
            c = Ctx(N)
            c.tge[i] = math.radians(tt)
            ok = False
            for sgn in (1, -1):
                for rep in range(3):
                    Y = X.copy()
                    Y[2 * N + i] += sgn * math.radians(tt - tau[i] + 0.3)
                    if rep:
                        Y[:2 * N] += rng.normal(0, 0.003, 2 * N)
                    if minimize_E(Y, c, Lt, maxiter=8000) <= 1e-20 and container_feasible(Y, Lt, tol=1e-10) \
                            and tilts_deg(Y)[i] >= tt - 1e-6:
                        ok = True
                        break
                if ok:
                    break
            if ok:
                lo = tt
            else:
                hi = tt
            if hi - lo < 0.2:
                break
        res.append(round(lo, 2))
    rec = dict(L=float(L0), basin=r['basin'], tilts=[round(float(v), 2) for v in tau], maxtilt=res,
               n_free20=int(sum(1 for i in range(N) if res[i] >= 20 and tau[i] < 20)),
               n_move5=int(sum(1 for i in range(N) if res[i] - tau[i] >= 5)), cpu_s=round(time.process_time() - t0, 1))
    out.write(json.dumps(rec) + '\n')
    out.flush()
    print('%.6f free(>=20) %d  moved>=5deg %d  cpu %.0fs' % (L0, rec['n_free20'], rec['n_move5'], rec['cpu_s']), flush=True)
