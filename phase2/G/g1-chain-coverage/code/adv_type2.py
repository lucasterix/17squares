"""adversarial closable radius of the type-fixed SAT chain bound over max-norm angle boxes (coordinate descent with
restarts, 4 candidate values per coordinate; F = min over the one-normal variants A/B).  FLOAT: the true minimum over
the box can only be lower, so the adversarial radius is still an UPPER estimate, but much sharper than sampling."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from boxrad import type_at, single_normal_types, typefixed_value, angle_groups, U
from chaincov import normalise
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
B = sorted(basins(), key=lambda e: e['L'])
# usage: adv_type2.py <basin ids | p:path ids> [exact(0/1)] [outname]
EXACT = bool(int(sys.argv[2])) if len(sys.argv) > 2 else False
OUT = sys.argv[3] if len(sys.argv) > 3 else 'adv_type2'
if sys.argv[1].startswith('p:'):
    XP = np.load(DIR + '/data/paths.npz')['X']
    items = [('path', int(x), XP[int(x)]) for x in sys.argv[1][2:].split(',')]
else:
    items = [('basin', int(x), B[int(x)]['sq']) for x in sys.argv[1].split(',')]
ids = items
radii = (0.003, 0.01, 0.03, 0.1, 0.19)
res = []
for src, b, X in ids:
    P, L = normalise(X)
    T = type_at(P); TA, TB = single_normal_types(P, T); phi0 = P[:, 2].copy(); n = len(P)
    GD = 0.0 if EXACT else 2.0      # rigid-square grammar needs no grid (tight at 194/194 basins with axes + face normals)
    F = lambda ph: min(typefixed_value(P, TA, ph, L, grid_deg=GD, exact=EXACT), typefixed_value(P, TB, ph, L, grid_deg=GD, exact=EXACT))
    F0 = F(phi0); row = dict(src=src, basin=b, L=L, F0=F0, fmin={}, exact=EXACT)
    groups = [g for g in angle_groups(P)[1:] if len(g) >= 2]
    r_adv = 0.0
    for r in radii:
        rng = np.random.default_rng(1000 + b)
        best = F0
        for start in range(2):
            x = rng.uniform(-1, 1, n) * r if start else np.zeros(n)
            fx = F(phi0 + x)
            for sweep in range(2):
                # collective moves: every tilted angle group rotated rigidly (the V-shape makes single moves blind to them)
                for g in groups:
                    for cand in (-r, -r / 2, r / 2, r):
                        y = x.copy(); y[g] = cand
                        fy = F(phi0 + y)
                        if fy < fx:
                            x, fx = y, fy
                for s in rng.permutation(n):
                    for cand in (-r, -r / 2, r / 2, r):
                        y = x.copy(); y[s] = cand
                        fy = F(phi0 + y)
                        if fy < fx:
                            x, fx = y, fy
            best = min(best, fx)
        row['fmin'][str(r)] = best - U
        if best <= U:
            break
        r_adv = r
    row['r_adv'] = r_adv
    res.append(row)
    print('%s %d L-U %.5f F0-U %.5f r_adv %.3f  minF-U by r: %s' % (src, b, L - U, F0 - U, r_adv, {k: round(v, 5) for k, v in row['fmin'].items()}), flush=True)
    if F0 <= U:
        row['r_adv'] = 0.0
json.dump(res, open(DIR + '/runs/%s.json' % OUT, 'w'), indent=1)
