"""a5 rule-5-style cross-check (FLOAT): genuine 16-square packings near E1 at side L < U (one of 2/4/13 removed,
found by a5_break) are evaluated in chart B' (own rows, a5_chart). Every wall/pair row must hold (best branch), and
the row that cannot be derived without the removed square (shelfmid / S4 / S13) must be the one that fails --
otherwise chart B' would have a point with d_L < 0, contradicting a2's fixed-side theorem."""
import json, numpy as np
from a5_break import solve, objL, gradL, random_start, unpack
from a5_model import E1, U, CORE, angdiff, check_packing, pair_best
from a5_chart import rows, BRANCHES, MULTI
import itertools
rng = np.random.default_rng(71)
names = {2: 'shelfmid', 4: 'S4', 13: 'S13'}
res = {}
for rm in (2, 4, 13):
    recs = []
    for r in range(8):
        v0 = random_start(rng, 0.01)
        v0[3 * rm:3 * rm + 3] = E1[rm]
        v, _ = solve(v0, 0.01, objL, gradL, removed=(rm,), rng=rng, slack=0.02)
        X, L = unpack(v)
        z = []
        for i in CORE:
            z += [X[i, 0] - E1[i, 0], X[i, 1] - E1[i, 1], angdiff(X[i, 2], E1[i, 2])]
        z = np.array(z)
        # genuine check of the 16 remaining squares
        wp = min(pair_best(X, i, j)[0] for i in range(17) for j in range(i + 1, 17)
                 if rm not in (i, j) and np.linalg.norm(X[i, :2] - X[j, :2]) < 1.5)
        # best branch: maximise the min over the non-special rows
        best = None
        for b in BRANCHES:
            rv = rows(z, L - U, b)
            core_part = rv[:-3]   # walls + pair rows
            sp = dict(S4=rv[-3], S13=rv[-2], shelfmid=rv[-1])
            key = core_part.min()
            if best is None or key > best[0]:
                best = (key, b, sp)
        recs.append(dict(L_minus_U=float(L - U), dz=float(np.abs(z).max()), genuine_pairmin=float(wp),
                         walls_pairs_min=float(best[0]), special={k: float(x) for k, x in best[2].items()}))
    res[names[rm]] = recs
    lm = min(recs, key=lambda o: o['L_minus_U'])
    print('removed', rm, 'min L-U', lm['L_minus_U'], 'dz', lm['dz'], 'walls/pairs min', lm['walls_pairs_min'],
          'special rows', lm['special'], flush=True)
    ok = all((o['L_minus_U'] >= -1e-12) or (o['special'][names[rm]] < 0 and o['walls_pairs_min'] >= -1e-9
             and min(v for k, v in o['special'].items() if k != names[rm]) >= -1e-9) for o in recs)
    print('  consistency (every L<U packing violates exactly the underivable row):', ok)
json.dump(res, open('power_chart.json', 'w'), indent=1)
