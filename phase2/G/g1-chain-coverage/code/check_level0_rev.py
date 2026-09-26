"""independent check of level-0 (no bend) values with general directions: the reviewer's own DP
(rev-b1-b4/code/my_level0.py: brute-force corner rules, value iteration, bisection on G(L); read-only import)
evaluated on axes + face normals + ONLY the directions used by our certificate.  Agreement means the certificate
found by our hull-closure DP is reproduced by a different algorithm."""
import sys, json, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/rev-b1-b4/code')
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
import my_level0 as M
from chaincov import normalise, chain_value, trace_tree
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
B = sorted(basins(), key=lambda e: e['L'])
d = np.load(DIR + '/data/paths.npz')
rng = np.random.default_rng(11)
confs = [('basin%d' % k, B[k]['sq']) for k in range(20)] + [('path%d' % k, d['X'][k]) for k in rng.choice(len(d['X']), 12, replace=False)]
out = []
for name, X in confs:
    P, L = normalise(X)
    r = chain_value(P, L, grid_deg=2.0, crit=True, bend=False, maxsweep=60, conv=1e-11)
    tr = trace_tree(r)
    degs = set()
    for (j, i, deg, g) in tr['links']:
        degs.add(deg % 180.0)
    for (i, d1, d2, dd) in tr['turns']:
        degs.update([d1 % 180.0, d2 % 180.0, dd % 180.0])
    degs.add(r['dir_deg'] % 180.0)
    D = M.dirset(P, None, extra=sorted(degs))
    lv = M.Level0(P, D)
    bb, gL = lv.best_bound(L, Llo=L - 0.5)
    out.append(dict(name=name, L=L, ours=r['c'], rev=bb, K_rev=len(D), diff=bb - r['c']))
    print('%-10s L-U %.6f ours slack %.3e  rev slack %.3e  K_rev %d  diff %.2e' % (name, L - U, L - r['c'], L - bb, len(D), bb - r['c']), flush=True)
json.dump(out, open(DIR + '/runs/check_level0_rev.json', 'w'), indent=1)
diffs = np.array([o['diff'] for o in out])
print('max |rev - ours| = %.3e over %d configs' % (np.abs(diffs).max(), len(out)))
