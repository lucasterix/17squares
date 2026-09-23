"""DISCOVERY ONLY (floats): location of E1V's void outside every region charged in check_void2.py
(4 wall trapezoids, 11 clean triangles, 2 inner corners, 5 wedge pockets).  Attributes each uncovered
void sample to the two nearest squares/walls.  Not evidence; the exact total is printed by check_void2.py."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as F
from sv2_kernel import *
from sv2_regions import *
import check_void2 as cv
sq = load_e1v(); L = V; R = cv.TAU
regs = [trapezoid(w, L, cv.HW[w]) for w in cv.HW]
nonclean = []
for q in sq:
    if tan_tilt(q) <= R: continue
    for nm, (O, A, B) in sorted(corner_triangles(q).items()):
        D = shrunk(O, A, B, R)
        others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
        if all(tan_tilt(o) <= R for o in others): regs.append(D)
        else: nonclean.append((q['i'], nm, D))
for (i1, i2, sx, sy) in cv.CORNERS:
    cs = corner_setup(sq, i1, i2, sx, sy); B, meet, tmin = ic_min_tilt(sq, cs)
    q3 = [q for q in meet if tan_tilt(q) == tmin][0]; S, C = SC(q3)
    regs.append(ic_region(cs, S, C)[0])
for a in cv.POCKETS:
    regs.append(tw_pocket(sq, *a)['poly'])
fr = [[(float(x), float(y)) for x, y in P] for P in regs]
fs = {q['i']: [(float(x), float(y)) for x, y in verts(q)] for q in sq}
fn = [(i, nm, [(float(x), float(y)) for x, y in D]) for i, nm, D in nonclean]
tilt = {q['i']: math.degrees(math.atan(float(tan_tilt(q)))) for q in sq}
def inpoly(p, P):
    sgn = None
    for k in range(len(P)):
        A = P[k]; B = P[(k + 1) % len(P)]
        c = (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        if c != 0:
            if sgn is None: sgn = c > 0
            elif sgn != (c > 0): return False
    return True
def dseg(p, A, B):
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = max(0, min(1, ((p[0] - A[0]) * dx + (p[1] - A[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - A[0] - t * dx, p[1] - A[1] - t * dy)
def dpoly(p, P):
    return min(dseg(p, P[k], P[(k + 1) % len(P)]) for k in range(len(P)))
Lf = float(L); N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; d = Lf / N
pairs = {}; rest = 0; intri = {}
for a in range(N):
    for b in range(N):
        p = ((a + .5) * d, (b + .5) * d)
        if any(inpoly(p, P) for P in fs.values()) or any(inpoly(p, P) for P in fr): continue
        rest += d * d
        ds = sorted([(dpoly(p, P), f'sq{i}') for i, P in fs.items()] +
                    [(p[0], 'wallL'), (Lf - p[0], 'wallR'), (p[1], 'wallB'), (Lf - p[1], 'wallT')])
        key = '|'.join(sorted([ds[0][1], ds[1][1]]))
        pairs[key] = pairs.get(key, 0) + d * d
        hit = [f'{i}{nm}' for i, nm, D in fn if inpoly(p, D)]
        if hit: intri[hit[0]] = intri.get(hit[0], 0) + d * d
print(f'void outside all charged regions ~ {rest:.4f}  (exact value in check_void2.py: 0.28462)')
print('by the two nearest obstacles (tilts in degrees):')
for k, v in sorted(pairs.items(), key=lambda kv: -kv[1])[:16]:
    t = ', '.join(f'{x}:{tilt[int(x[2:])]:.1f}' for x in k.split('|') if x.startswith('sq'))
    print(f'  {k:14s} {v:.4f}   [{t}]')
print('of which inside non-clean interface triangles:', round(sum(intri.values()), 4))
for k, v in sorted(intri.items(), key=lambda kv: -kv[1])[:8]: print('  ', k, round(v, 4))
