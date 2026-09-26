"""a5: power controls for the chart search (FLOAT): with S4 / S13 / shelfmid dropped the chart must admit
z != 0 at d_L <= 0 (a1b/a3: nonzero first-order cones). 16 random branches x 4 targets each."""
import json, numpy as np
from a5_chart import iso, BRANCHES
rng = np.random.default_rng(51)
res = {}
for drop in (('S4',), ('S13',), ('shelf',)):
    br = [BRANCHES[i] for i in rng.choice(len(BRANCHES), 16, replace=False)]
    out = iso(rng, 4, drop=drop, branches=br)
    feas = [o for o in out if o['minrow'] >= -1e-10]
    m = max(feas, key=lambda o: o['zmax'])
    nb = sum(1 for b in set(tuple(o['branch']) for o in feas if o['zmax'] > 1e-4))
    res['-'.join(drop)] = dict(max_zmax=m['zmax'], dL=m['dL'], minrow=m['minrow'], branches_with_motion=nb, nbranches=16)
    print(drop, 'max |z| feasible at dL<=0:', m['zmax'], 'dL', m['dL'], 'minrow', m['minrow'], 'branches with |z|>1e-4:', nb, '/16', flush=True)
json.dump(res, open('chart_negctl.json', 'w'), indent=1)
