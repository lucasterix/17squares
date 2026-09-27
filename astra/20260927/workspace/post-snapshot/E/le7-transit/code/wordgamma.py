"""FLOAT: how many separations must a free-angle word contain to hold the +-w box?  W_gamma = pairs of the record's full type
whose separation (along the typed normal) at the record's LP optimum is <= gamma.  Adversarial box minimum (upper estimate)
of the exact fixed-angle LP over W_gamma + walls.  Reports the smallest gamma that stays above U.
usage: wordgamma.py <census.jsonl> <nrec> <w_rad> <out.jsonl>"""
import sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, adv_min, full_type, U, n
from nlp import normalize

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, NR, W, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
GAM = [0.02, 0.05, 0.1, 0.2, 0.4, 0.8]
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][:NR]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])


def gap_along(X, a):
    q, o, k = a
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    ang = t[q] + k * np.pi / 2
    D = t[o] - t[q]
    return math.cos(ang) * (x[o] - x[q]) + math.sin(ang) * (y[o] - y[q]) - 0.5 - 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))


for r in R:
    k = r['k']
    if k in done:
        continue
    t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:]
    Tf = [a[:3] for a in full_type(X0)]
    v0, z0 = Word(Tf).value(th, want_x=True)
    Xs = np.concatenate([z0[:n], z0[n:2 * n], th])
    g = np.array([gap_along(Xs, a) for a in Tf])
    row = dict(k=k, L0=L0, w=W, res={})
    rng = np.random.default_rng(k)
    first = None
    for gam in GAM:
        Wd = [a for a, gg in zip(Tf, g) if gg <= gam]
        b, x, ne = adv_min(Word(Wd), th, W, rng, budget=700)
        row['res']['%g' % gam] = [len(Wd), b]
        if b > U and first is None:
            first = gam
            break
    row['first_gamma'] = first
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
