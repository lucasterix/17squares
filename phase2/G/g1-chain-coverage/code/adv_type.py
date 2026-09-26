"""adversarial minimisation of the type-fixed SAT chain bound F over the max-norm angle box of radius r around a basin
(coordinate descent with random restarts; F = min over the two one-normal variants).  Tests the sampled 'cap' radii."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from boxrad import type_at, single_normal_types, typefixed_value, U
from chaincov import normalise
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
B = sorted(basins(), key=lambda e: e['L'])
res = []
for b in [int(x) for x in sys.argv[1].split(',')]:
    P, L = normalise(B[b]['sq'])
    T = type_at(P); TA, TB = single_normal_types(P, T); phi0 = P[:, 2].copy(); n = len(P)
    F = lambda ph: min(typefixed_value(P, TA, ph, L), typefixed_value(P, TB, ph, L))
    for r in (0.01, 0.05, 0.19):
        rng = np.random.default_rng(b)
        best = F(phi0); bestx = np.zeros(n); nev = 1
        for start in range(3):
            x = rng.uniform(-1, 1, n) * r if start else np.zeros(n)
            fx = F(phi0 + x); nev += 1
            for sweep in range(3):
                for s in rng.permutation(n):
                    for cand in (-r, -r / 2, r / 2, r):
                        y = x.copy(); y[s] = cand
                        fy = F(phi0 + y); nev += 1
                        if fy < fx:
                            x, fx = y, fy
            if fx < best:
                best, bestx = fx, x
        res.append(dict(basin=b, L=L, r=r, F0=F(phi0), Fmin=best, nev=nev))
        print('basin %d L-U %.5f r %.2f: F0-U %.5f  adversarial min F-U %.5f (%d evals)' % (b, L - U, r, F(phi0) - U, best - U, nev), flush=True)
json.dump(res, open(DIR + '/runs/adv_type_%s.json' % sys.argv[1].replace(',', '-'), 'w'), indent=1)
