"""Validity/negative control for the grid-augmented level-0 bound (own code my_level0.py), FLOAT:
(1) E1 (80-digit data rounded to double): bound must be <= U (and = U: E1 is chain-tight);
(2) dilated+jiggled catalogue basins (SAT-feasible by own check): bound must be <= L';
(3) negative control: the same packings declared to live in a container 1e-3 smaller -> G(Lfake) > 0 expected when tight-ish."""
import sys, os, json, math, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import my_level0 as M
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
U = 4.675530093604550951634
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])
def norm(P):
    V = M.verts(P); mn = V.reshape(-1, 2).min(0); mx = V.reshape(-1, 2).max(0)
    P = P.copy(); P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
    return P, float(max(mx - mn))
def overlap_depth(P):
    V = M.verts(P); worst = -1e9
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            best = -1e9
            for t in (P[i, 2], P[j, 2]):
                for kk in range(4):
                    d = np.array([math.cos(t + kk * math.pi / 2), math.sin(t + kk * math.pi / 2)])
                    best = max(best, (V[j] @ d).min() - (V[i] @ d).max())
            worst = max(worst, -best)
    return worst
grid = float(sys.argv[1]); nrep = int(sys.argv[2])
rng = np.random.default_rng(12345)
out = dict(grid=grid, e1=None, dil=[], negctl=[])
# (1) E1
import e1 as E
PE = np.array([(float(x), float(y), float(a)) for (x, y, a) in E.SQ]); PE, LE = norm(PE)
lv = M.Level0(PE, M.dirset(PE, grid)); gE, _ = lv.G(LE)
bE, _ = lv.best_bound(LE)
out['e1'] = dict(L=LE, G_at_L=gE, bound=bE)
print('E1: L %.12f G(L) %.2e bound %.12f' % (LE, gE, bE), flush=True)
viol = 0
for rep in range(nrep):
    q = [4, 5, 6, 7, 9][rep % 5]
    P, L = norm(np.array(B[q]['sq'], float))
    lam = 1.0 + rng.uniform(0.002, 0.02)
    P2 = P.copy(); P2[:, :2] *= lam
    P2[:, :2] += rng.normal(0, 0.1 * (lam - 1), size=(len(P), 2))
    ov = overlap_depth(P2)
    if ov > 0:
        continue
    P2, L2 = norm(P2)
    lv = M.Level0(P2, M.dirset(P2, grid))
    g, _ = lv.G(L2)
    ok = g <= 1e-9
    viol += (not ok)
    out['dil'].append(dict(q=q, lam=lam, L2=L2, G=g, ok=bool(ok)))
    gf, _ = lv.G(L2 - 1e-3)
    out['negctl'].append(dict(q=q, Lfake=L2 - 1e-3, G=gf))
    print('rep %d q %d lam %.4f L2 %.6f G(L2) %.3e %s  G(L2-1e-3) %.3e' % (rep, q, lam, L2, g, 'OK' if ok else 'VIOLATION', gf), flush=True)
out['violations'] = viol
json.dump(out, open(os.path.join(HERE, '..', 'runs', 'validity_grid%g.json' % grid), 'w'), indent=1)
print('violations', viol, 'of', len(out['dil']))
