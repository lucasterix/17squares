"""negative controls: invalid rule variants must produce c > L on genuine packings; valid ones never."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
d = np.load(DIR + '/data/paths.npz')
rng = np.random.default_rng(7)
idx = rng.choice(len(d['X']), 60, replace=False)
confs = [normalise(d['X'][k]) for k in idx] + [normalise(b['sq']) for b in basins()[:60]]
res = {}
for name, kw in [('valid_full', dict()), ('valid_rob', dict(crit=False, robust=True)),
                 ('nocorr_tol0.05', dict(negctl='nocorr', tol=0.05)), ('bend2', dict(negctl='bend2')),
                 ('fakeL_-0.01', dict())]:
    viol = 0; worst = -1e9
    for P, L in confs:
        if name.startswith('fakeL'):
            # container claimed 0.01 smaller while P does not fit: the theorem's hypothesis fails;
            # the DP value is L-independent except for tree selection, so c stays > claimed L on tight packings
            r = chain_value(P, L - 0.01, maxsweep=15)
            v = r['c'] - (L - 0.01)
        else:
            r = chain_value(P, L, maxsweep=15, **kw)
            v = r['c'] - L
        worst = max(worst, v); viol += int(v > 1e-9)
    res[name] = dict(n=len(confs), n_c_gt_L=viol, max_c_minus_L=worst)
    print(name, res[name], flush=True)
json.dump(res, open(DIR + '/runs/negctl.json', 'w'), indent=1)
