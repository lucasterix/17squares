"""FLOAT: greedy cover of the sampled angle box by a few supports.  Candidate supports = the 8 most frequent optimal supports +
the centre support; a support S covers a sample theta if the S-restricted LP (S + walls) is > U there.  Reports the greedy
number of supports needed to cover all samples (a lower-level proxy for the pieces of a parametric-dual certificate).
usage: supports_cover.py <census.jsonl> <nrec> <w> <nsamp> -> runs/supports_cover.json"""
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
    k = r['k']; Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]])); th = X0[2 * n:]
    Tf = [a[:3] for a in full_type(X0)]
    rng = np.random.default_rng(k + 7)
    xs = [np.zeros(n)] + [rng.choice([-W, W], n) if s % 2 else rng.uniform(-W, W, n) for s in range(1, NS + 1)]
    cnt = {}
    for x in xs:
        Xs = X0.copy(); Xs[2 * n:] = th + x
        _, ys, _ = lp_fixed(Xs, Tf)
        key = tuple(i for i, y in enumerate(ys) if y > 1e-9); cnt[key] = cnt.get(key, 0) + 1
    cand = [c for c, _ in sorted(cnt.items(), key=lambda t: -t[1])[:8]]
    cov = []
    for S in cand:
        wd = Word([Tf[i] for i in S])
        cov.append(set(j for j, x in enumerate(xs) if wd.value(th + x) > U))
    left = set(range(len(xs))); used = 0
    while left:
        j = max(range(len(cand)), key=lambda q: len(cov[q] & left))
        if not cov[j] & left:
            break
        left -= cov[j]; used += 1
    rows.append(dict(k=k, n_samples=len(xs), candidates=len(cand), greedy_used=used, uncovered=len(left)))
    print(rows[-1])
json.dump(dict(w=W, rows=rows), open(ME + '/runs/supports_cover.json', 'w'), indent=1)
