"""DISCOVERY ONLY (floats): where is E1V's void that lies outside every region used
(walls, 11 clean triangles, 2 inner corners, 3 wedge pockets)?"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as F
from sv2_kernel import *
from sv2_regions import *
sq = load_e1v(); L = V; R = F(1, 64)
hw = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
regs = [trapezoid(w, L, hw[w]) for w in hw]
alltri = []
for q in sq:
    if tan_tilt(q) <= R: continue
    for nm, (O, A, B) in sorted(corner_triangles(q).items()):
        D = shrunk(O, A, B, R)
        others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
        if all(tan_tilt(o) <= R for o in others): regs.append(D)
        else: alltri.append((q['i'], nm, D))
for (i1, i2, sx, sy) in [(6, 9, 1, 1), (16, 12, -1, 1)]:
    cs = corner_setup(sq, i1, i2, sx, sy); B, meet, tmin = ic_min_tilt(sq, cs)
    q3 = [q for q in meet if tan_tilt(q) == tmin][0]; S, C = SC(q3)
    regs.append(ic_region(cs, S, C)[0])
for args in [(7, 1, 8, 2, 1, F(1), F(7, 8)), (15, 1, 3, 2, -1, F(1), F(1)), (5, 0, 16, 2, 1, F(1), F(1, 2))]:
    regs.append(tw_pocket(sq, *args)['poly'])
fr = [[(float(x), float(y)) for x, y in P] for P in regs]
fs = [[(float(x), float(y)) for x, y in verts(q)] for q in sq]
ft = [(i, nm, [(float(x), float(y)) for x, y in D]) for i, nm, D in alltri]
def inpoly(p, P):
    n = len(P); s = 0
    sgn = None
    for k in range(n):
        A = P[k]; B = P[(k + 1) % n]
        c = (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        if c != 0:
            if sgn is None: sgn = c > 0
            elif sgn != (c > 0): return False
    return True
Lf = float(L); N = 400; d = Lf / N
cells = {}; tri_rest = {}; rest = 0
for a in range(N):
    for b in range(N):
        p = ((a + .5) * d, (b + .5) * d)
        if any(inpoly(p, P) for P in fs) or any(inpoly(p, P) for P in fr): continue
        rest += d * d
        hit = [f'{i}{nm}' for i, nm, D in ft if inpoly(p, D)]
        key = hit[0] if hit else 'none'
        tri_rest[key] = tri_rest.get(key, 0) + d * d
        k2 = (int(p[0] / 0.5), int(p[1] / 0.5)); cells[k2] = cells.get(k2, 0) + d * d
print('void outside all used regions ~', round(rest, 4))
for k, v in sorted(tri_rest.items(), key=lambda kv: -kv[1])[:14]: print('  in non-clean triangle', k, round(v, 4))
for k, v in sorted(cells.items(), key=lambda kv: -kv[1])[:12]:
    print('  box x[%.1f,%.1f] y[%.1f,%.1f]: %.4f' % (k[0] * .5, k[0] * .5 + .5, k[1] * .5, k[1] * .5 + .5, v))
