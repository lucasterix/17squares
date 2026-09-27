"""FLOAT prototype of a parametric-dual (word-cover) certificate for a type-fixed angle box with FREE centres.
cover = [S0] (optimal dual support of the full-type LP at the record's angles).  Loop: adversarially minimise
F(theta) = max_{S in cover} v_S(theta) over the box (v_S = exact LP over the separations S + all walls, a valid bound for every
packing containing S, Lemma WB); if the minimum found is > U, stop (FLOAT pass: the box is covered by |cover| words);
else add the optimal support of the full-type LP at the counterexample angles.  Reports |cover| and the final margin.
Upper-estimate caveat: the adversarial search can miss worse points, so 'pass' is FLOAT evidence only.
usage: cegar_cover.py <census.jsonl> <start> <stop> <w> <maxit> <out.jsonl>"""
import sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, full_type, U, n, angle_groups
from nlp import normalize, lp_fixed

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
CEN, A, B, W, MAXIT, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
d = np.load(ME + '/data/transit663.npz')
R = [json.loads(l) for l in open(CEN)][A:B]


class MaxWord:
    def __init__(self, words):
        self.words = words

    def value(self, theta):
        return max(w.value(theta) for w in self.words)


def adv(Fobj, th0, w, rng, budget=500):
    """coordinate search (candidates +-w, +-w/2; group moves; 2 restarts) for min of Fobj.value over the box."""
    nev = [0]

    def F(x):
        nev[0] += 1
        return Fobj.value(th0 + x)
    groups = [g for g in angle_groups(th0) if len(g) >= 2]
    best, bx = F(np.zeros(n)), np.zeros(n)
    for rs in range(3):
        x = np.zeros(n) if rs == 0 else rng.choice([-w, w], n)
        fx = F(x)
        for sw in range(2):
            imp = False
            for g in groups:
                for c in (-w, -w / 2, w / 2, w):
                    y = x.copy(); y[g] = c; fy = F(y)
                    if fy < fx - 1e-13:
                        x, fx, imp = y, fy, True
            for s in rng.permutation(n):
                for c in (-w, -w / 2, w / 2, w):
                    y = x.copy(); y[s] = c; fy = F(y)
                    if fy < fx - 1e-13:
                        x, fx, imp = y, fy, True
                if nev[0] > budget:
                    break
            if not imp or nev[0] > budget:
                break
        if fx < best:
            best, bx = fx, x.copy()
        if nev[0] > budget:
            break
    return best, bx


for r in R:
    k = r['k']; t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]])); th = X0[2 * n:]
    Tf = [a[:3] for a in full_type(X0)]
    rng = np.random.default_rng(k)
    _, ys, _ = lp_fixed(X0, Tf)
    sups = [tuple(i for i, y in enumerate(ys) if y > 1e-9)]
    words = [Word([Tf[i] for i in sups[0]])]
    hist = []
    ok = False
    for it in range(MAXIT):
        b, x = adv(MaxWord(words), th, W, rng)
        hist.append(float(b - U))
        if b > U:
            ok = True
            break
        Xs = X0.copy(); Xs[2 * n:] = th + x
        _, ys, _ = lp_fixed(Xs, Tf)
        S = tuple(i for i, y in enumerate(ys) if y > 1e-9)
        if S in sups:
            break
        sups.append(S); words.append(Word([Tf[i] for i in S]))
    row = dict(k=k, L0=L0, w=W, ok=ok, n_words=len(words), word_sizes=[len(s) for s in sups], margins=hist, cpu=time.process_time() - t0)
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
    print(row)
