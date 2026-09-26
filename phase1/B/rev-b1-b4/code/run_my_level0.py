import sys, os, json, math, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import my_level0 as M
U = 4.675530093604550951634
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])
def norm(P):
    V = M.verts(P); mn = V.reshape(-1, 2).min(0); mx = V.reshape(-1, 2).max(0)
    P = P.copy(); P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
    return P, float(max(mx - mn))
ids = sys.argv[1].split(','); grids = [None if g == '0' else float(g) for g in sys.argv[2].split(',')]
res = []
for idq in ids:
    P, L = norm(np.array(B[int(idq[1:])]['sq'], float))
    for g in grids:
        t0 = time.time()
        degs = M.dirset(P, g)
        lv = M.Level0(P, degs)
        bb, gL = lv.best_bound(L)
        r = dict(id=idq, L=L, margin=L - U, grid=g, K=len(degs), nrules=len(lv.rk), bound=bb, slack=L - bb, G_at_L=gL, secs=time.time() - t0)
        res.append(r)
        print('%s grid %s K %d rules %d  bound %.9f  slack %.6f  margin %.6f  G(L)=%.2e  %.1fs' % (idq, g, len(degs), len(lv.rk), bb, L - bb, L - U, gL, time.time() - t0), flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'runs', 'my_level0_%s_%s.json' % (sys.argv[1].replace(',', '-'), sys.argv[2].replace(',', '-'))), 'w'), indent=1)
