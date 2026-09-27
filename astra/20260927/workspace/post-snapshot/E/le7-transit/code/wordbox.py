"""Generalised word test on angle boxes (FLOAT).
For a transit record T: tau = single separation type at T; X* = typed-LP optimum at T's angles (typed polish, w = 0).
Word W_gamma = pairs of tau whose separation along the typed normal is <= gamma at X* (gamma = 1e-6: contacts).
m_word(gamma, w) = min over angles in T's box (half-width w) and all positions of L subject to the W_gamma separations
+ all wall rows (a relaxation, valid for every packing that satisfies the word's separations).  Pass: m_word > U.
Local NLP with 3 starts (box centre + 2 random box points): an UPPER estimate of the box minimum (FLOAT).
usage: wordbox.py <census.jsonl> <nrec> <out.jsonl>"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nlp import n, U, normalize, polish_typed, single_type

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, NREC, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][:NREC]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])
GAM = [1e-6, 0.01, 0.05, 0.2, 9.0]
WS = [float(np.radians(0.5)), float(np.radians(1.0)), float(np.radians(2.0))]


def sep_along(X, a):
    q, o, k = a[0], a[1], a[2]
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ang = t[q] + k * np.pi / 2
    D = t[o] - t[q]
    h = 0.5 * (abs(np.cos(D)) + abs(np.sin(D)))
    return np.cos(ang) * (x[o] - x[q]) + np.sin(ang) * (y[o] - y[q]) - 0.5 - h


for r in R:
    k = r['k']
    if k in done:
        continue
    t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:].copy()
    typ = single_type(X0)
    o0 = polish_typed(X0, typ, th, th)
    Xs = o0['X']
    gaps = np.array([sep_along(Xs, a) for a in typ])
    row = dict(k=k, L0=L0, v0=o0['L'], ntyp=len(typ), res={})
    rng = np.random.default_rng(k)
    for g in GAM:
        W = [a for a, gg in zip(typ, gaps) if gg <= g]
        sq = sorted(set([a[0] for a in W] + [a[1] for a in W]))
        for w in WS:
            best = None
            for s in range(3):
                Xst = Xs.copy()
                if s > 0:
                    Xst[2 * n:] = th + rng.uniform(-w, w, n)
                o = polish_typed(Xst, W, th - w, th + w)
                if o['maxviol'] < 1e-8 and (best is None or o['L'] < best):
                    best = o['L']
            row['res']['%g|%.5f' % (g, w)] = [len(W), len(sq), best]
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
