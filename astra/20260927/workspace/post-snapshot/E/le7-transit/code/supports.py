"""FLOAT: how many distinct optimal dual supports (L-determining separation sets) does the exact fixed-angle LP of the full type
use inside the +-w angle box around a transit record?  Samples: box vertices-like random sign vectors (x w) and uniform points.
A parametric-dual certificate needs at least one piece per support that is optimal somewhere (lower estimate of the pieces).
Also: for the support S0 at the centre, the fraction of samples where the S0-restricted LP (S0 + walls) stays > U.
usage: supports.py <census.jsonl> <nrec> <w> <nsamp> -> runs/supports.json"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, full_type, U, n
from nlp import normalize, lp_fixed

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, NR, W, NS = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][:NR]
rows = []
for r in R:
    k = r['k']
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:]
    Tf = [a[:3] for a in full_type(X0)]
    rng = np.random.default_rng(k)
    sups = {}
    S0 = None; W0 = None; ok0 = 0
    vmin = 9.0
    for s in range(NS + 1):
        if s == 0:
            x = np.zeros(n)
        elif s % 2:
            x = rng.choice([-W, W], n)
        else:
            x = rng.uniform(-W, W, n)
        Xs = X0.copy(); Xs[2 * n:] = th + x
        v, ys, yw = lp_fixed(Xs, Tf)
        vmin = min(vmin, v)
        key = tuple(i for i, y in enumerate(ys) if y > 1e-9)
        sups[key] = sups.get(key, 0) + 1
        if s == 0:
            S0 = key; W0 = Word([Tf[i] for i in S0])
        else:
            ok0 += int(W0.value(th + x) > U)
    rows.append(dict(k=k, L0=L0, n_supports=len(sups), top_support_share=max(sups.values()) / (NS + 1), S0_size=len(S0),
                     S0_holds_frac=ok0 / NS, min_lp_minus_U=vmin - U))
    print(rows[-1])
out = dict(w=W, nsamp=NS, rows=rows, median_supports=float(np.median([x['n_supports'] for x in rows])),
           median_S0_holds=float(np.median([x['S0_holds_frac'] for x in rows])))
json.dump(out, open(ME + '/runs/supports.json', 'w'), indent=1)
print('median distinct supports', out['median_supports'], 'median S0 holds', out['median_S0_holds'])
