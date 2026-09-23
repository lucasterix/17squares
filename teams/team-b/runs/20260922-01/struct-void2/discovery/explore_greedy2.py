"""DISCOVERY (exact arithmetic, exploratory greedy parameter choice), version 2: as explore_greedy.py but
with the signed-window inner corners of Theorem 3 (sv2_regions.ic_region_window) and the as-stated
untouched-triangle terms (c = 0).  Output: pocket parameter sets and the resulting total (not evidence;
check_void2.py re-verifies whatever is chosen)."""
import os, sys, time, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as F
from sv2_kernel import *
from sv2_regions import *
t0 = time.time()
sq = load_e1v(); L = V; R = F(1, 64)
hw = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
earlier = [trapezoid(w, L, hw[w]) for w in hw]
tot = sum(mw_bound(sq, w, L, hw[w]) for w in hw)
for q in sq:
    if tan_tilt(q) <= R: continue
    beta = beta_bound(q, R)
    for nm, (O, A, B) in sorted(corner_triangles(q).items()):
        D = shrunk(O, A, B, R)
        others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
        if all(tan_tilt(o) <= R for o in others):
            a, _ = minus_union_area(D, earlier); ck = beta if others else F(0)
            tot += a - min(ck, a); earlier.append(D)
for (i1, i2, sx, sy) in [(6, 9, 1, 1), (16, 12, -1, 1)]:
    cs = corner_setup(sq, i1, i2, sx, sy)
    K = ic_region_window(sq, cs)[0]; a, _ = minus_union_area(K, earlier); tot += a; earlier.append(K)
print('after walls, clean triangles, signed corners:', float(tot))
cands = [(7, 1, 8, 2), (15, 1, 3, 2), (5, 0, 16, 2), (3, 2, 7, 0), (7, 0, 3, 2), (9, 2, 13, 3),
         (6, 2, 3, 3), (12, 3, 13, 0), (16, 3, 4, 0), (10, 0, 7, 1), (10, 1, 0, 2), (15, 2, 7, 3), (1, 1, 7, 2), (14, 0, 0, 1)]
grid = [F(k, 16) for k in range(2, 17)]
chosen = []
while True:
    best = None
    for (iY, kY, iX, eX) in cands:
        for tw in (1, -1):
            for af in grid:
                for b in grid:
                    try:
                        W = tw_pocket(sq, iY, kY, iX, eX, tw, af, b)
                    except AssertionError:
                        continue
                    a, _ = minus_union_area(W['poly'], earlier)
                    gain = a - min(W['cov'], a)
                    if best is None or gain > best[0]:
                        best = (gain, (iY, kY, iX, eX, tw, af, b), W, a)
    if best is None or best[0] <= F(1, 1000):
        break
    g, args, W, a = best
    act = a - piece_cover(W['poly'], earlier, sq)
    print(f"pick {W['name']:14s} args={args} delta={math.degrees(math.acos(float(W['cosd']))):.2f} |Pi|={float(W['area']):.4f} "
          f"cov={float(W['cov']):.4f} new={float(a):.4f} gain={float(g):.4f} actual={float(act):.4f}", flush=True)
    tot += g; earlier.append(W['poly']); chosen.append(args)
print('total', float(tot), 'fraction', float(tot / (V * V - 17)), 'time', round(time.time() - t0, 1))
print(chosen)
