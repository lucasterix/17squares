"""DISCOVERY (exact arithmetic, exploratory parameter scan): gains of candidate wedge pockets on E1V
after walls, clean triangles and inner corners."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as F
from sv2_kernel import *
from sv2_regions import *
t0 = time.time()
sq = load_e1v(); L = V
R = F(1, 64)
hw = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
T = {w: trapezoid(w, L, hw[w]) for w in hw}
mw = {w: mw_bound(sq, w, L, hw[w]) for w in hw}
print('MW', {w: round(float(v), 5) for w, v in mw.items()}, 'sum', float(sum(mw.values())))
earlier = list(T.values())
tot = sum(mw.values())
clean = []
for q in sq:
    if tan_tilt(q) <= R: continue
    assert uniqueness_ok(q, R)
    beta = beta_bound(q, R)
    for nm, (O, A, B) in sorted(corner_triangles(q).items()):
        D = shrunk(O, A, B, R)
        others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
        if all(tan_tilt(o) <= R for o in others):
            clean.append((q['i'], nm, D, beta))
for (i, nm, D, beta) in clean:
    a, _ = minus_union_area(D, earlier)
    tot += a - min(beta, a)
    earlier.append(D)
print('after walls+clean triangles:', float(tot))
for (i1, i2, sx, sy) in [(6, 9, 1, 1), (16, 12, -1, 1)]:
    cs = corner_setup(sq, i1, i2, sx, sy)
    B, meet, tmin = ic_min_tilt(sq, cs)
    q3 = [q for q in meet if tan_tilt(q) == tmin][0]
    S, C = SC(q3)
    K, aK, _ = ic_region(cs, S, C)
    a, _ = minus_union_area(K, earlier)
    print('corner', (i1, i2), '|K|', float(aK), 'new piece', float(a))
    tot += a
    earlier.append(K)
print('after corners:', float(tot), 'time', round(time.time() - t0, 1))
cands = [(7, 1, 8, 2), (15, 1, 3, 2), (6, 2, 3, 3), (12, 3, 13, 0), (16, 3, 4, 0), (5, 0, 16, 2),
         (1, 1, 7, 2), (10, 0, 7, 1), (10, 1, 0, 2), (14, 0, 0, 1), (15, 2, 7, 3)]
grid_a = [F(k, 8) for k in range(2, 9)]
grid_b = [F(k, 8) for k in range(2, 9)]
res = []
for (iY, kY, iX, eX) in cands:
    for tw in (1, -1):
        best = None
        for af in grid_a:
            for b in grid_b:
                try:
                    W = tw_pocket(sq, iY, kY, iX, eX, tw, af, b)
                except AssertionError:
                    continue
                a, _ = minus_union_area(W['poly'], earlier)
                gain = a - min(W['cov'], a)
                if best is None or gain > best[0]:
                    best = (gain, af, b, W, a)
        if best:
            g, af, b, W, a = best
            act = a - piece_cover(W['poly'], earlier, sq)
            print(f"{W['name']:16s} delta={float(__import__('math').degrees(__import__('math').acos(float(W['cosd'])))):6.2f} "
                  f"a_frac={af} b={b} |Pi|={float(W['area']):.4f} cov={float(W['cov']):.4f} new={float(a):.4f} gain={float(g):.4f} actual_void_new={float(act):.4f}")
            res.append(best)
print('time', round(time.time() - t0, 1))
