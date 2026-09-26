"""a5: chart-level side-growth falsification (FLOAT). For every raw branch: target (phi7,+1) (weakest face th7+)
plus 1 random (j,sigma); z_j fixed to sigma*delta, |z|_inf <= delta, minimise d_L. a2 claims d_L > 0.006741 delta
(delta<=1/125) and d_L > 0.006 delta (delta<=1/100) on chart B'. Results are written per delta as they finish."""
import json, sys, numpy as np
from a5_chart import growth, BRANCHES, NZ
rng = np.random.default_rng(int(sys.argv[1]))
res = {}
for delta, eps in ((0.008, 0.006741), (0.01, 0.006)):
    out = []
    for b in BRANCHES:
        tg = [(17, 1), (int(rng.integers(0, NZ)), int(rng.choice([-1, 1])))]
        out += growth(rng, delta, None, branches=[b], js=tg)
    feas = [o for o in out if o['minrow'] >= -1e-10]
    m = min(feas, key=lambda o: o['ratio'])
    viol = [o for o in feas if o['ratio'] <= eps]
    res[str(delta)] = dict(runs=len(out), feasible=len(feas), min_ratio=m['ratio'], argmin=(m['j'], m['s'], m['branch']),
                           claimed_eps=eps, violations=len(viol),
                           th7plus_min=min(o['ratio'] for o in feas if o['j'] == 17 and o['s'] == 1))
    print(delta, res[str(delta)], flush=True)
    json.dump(res, open('chart_growth.json', 'w'), indent=1)
