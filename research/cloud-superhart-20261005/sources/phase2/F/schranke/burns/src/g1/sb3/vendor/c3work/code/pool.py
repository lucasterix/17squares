"""Weight-system pool: class minima for the 9 standard untied classes (4 corners, 4 sides,
interior) at side U, and pattern coverage checks (all D4 images).

Float (exploration) version: class minima via untied float sweeps on a fine angle grid
(b = 0.49992, i.e. core of the 1/6000 interval chain).  The exact version is exact_pool.py.
"""
import sys, os, pickle, json, itertools
import numpy as np
from untied_lp import untied_systems, UntiedClassLP
from frame_patterns import patterns, d4_images, WALLS

L = 4.675530093604551; D = 0.8
CB = {'BL': (0, D, 0, D), 'BR': (L - D, L, 0, D), 'TR': (L - D, L, L - D, L), 'TL': (0, D, L - D, L)}
SB = {'B': (D, L - D, 0, D), 'R': (L - D, L, D, L - D), 'T': (D, L - D, L - D, L), 'L': (0, D, D, L - D)}
CLASSES = [('interior', (D, L - D, D, L - D))] + [('corner_' + c, CB[c]) for c in ['BL', 'BR', 'TR', 'TL']] + \
          [('side_' + w, SB[w]) for w in 'BRTL']


def class_minima(S, Sm, w, step_deg=0.25, b=0.49992):
    ths = np.radians(np.arange(0, 45 + 1e-9, step_deg))
    ivs = [dict(t=np.tan(t / 2), B=2 * b, r=(np.cos(t) + np.sin(t)) / 2) for t in ths]
    lp = UntiedClassLP(S, Sm, L, [dict(n=1, boxes=[CLASSES[0][1]])], ivs)
    W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
    M = float(S.cost @ w)
    out = {}
    for name, box in CLASSES:
        m = np.inf
        for mirror in (False, True):
            for iv in lp.ivs:
                for v, p in lp.sweep(iv, box, mirror, W, 1e300, 1):
                    m = min(m, v)
        out[name] = m
    return out, M


def excludes(gam, M, pattern, slack=0.0):
    cs, sd = pattern
    f = len(cs) + sum(sd)
    tot = (17 - f) * gam['interior'] + sum(gam['corner_' + c] for c in cs) + sum(n * gam['side_' + w] for w, n in zip(WALLS, sd))
    return tot - M > slack, tot - M


def coverage(pool, fs, slack=0.0):
    res = {}
    for f in fs:
        for p in patterns(f):
            best = None
            for key, (gam, M) in pool.items():
                for img in d4_images(frozenset(p[0]), dict(zip(WALLS, p[1]))):
                    ok, marg = excludes(gam, M, img, slack)
                    if best is None or marg > best[1]:
                        best = (key, marg, img)
            res[(f, p)] = best
    return res


if __name__ == '__main__':
    keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
    S, Sm, parent = untied_systems(L, keep)
    pool = {}
    if os.path.exists('pool_float.pkl'):
        pool = pickle.load(open('pool_float.pkl', 'rb'))
    for fn in sys.argv[1:]:
        if fn in pool:
            continue
        d = pickle.load(open(fn, 'rb'))
        w = np.asarray(d['w'])
        if len(w) != len(S.orbits):
            print('skip (size mismatch)', fn, len(w), len(S.orbits)); continue
        gam, M = class_minima(S, Sm, w)
        pool[fn] = (gam, M)
        print(fn, 'M %.4f' % M, {k: round(v, 4) for k, v in gam.items()}, flush=True)
        pickle.dump(pool, open('pool_float.pkl', 'wb'))
    res = coverage(pool, range(0, 17))
    from collections import Counter
    cnt = Counter()
    for (f, p), b in res.items():
        cnt[(f, b is not None and b[1] > 0)] += 1
    for f in range(17):
        print('f', f, 'covered', cnt[(f, True)], 'of', cnt[(f, True)] + cnt[(f, False)])
