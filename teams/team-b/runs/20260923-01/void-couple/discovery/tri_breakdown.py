"""DISCOVERY (exact arithmetic, but exploratory): per corner triangle of E1V, who meets it and its
actual void.  Not a certificate."""
import os, sys, math
sys.dont_write_bytecode = True   # do not create caches in other workers' directories
RUN1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '20260922-01', 'struct-void2')
sys.path.insert(0, os.path.abspath(RUN1))
from sv2_kernel import *          # noqa
import check_void2 as cv          # noqa

sq = load_e1v(); R = cv.TAU
Ps = [verts(q) for q in sq]
tot = 0
for q in sq:
    if tan_tilt(q) <= R:
        continue
    for nm, (O, A, B) in sorted(corner_triangles(q).items()):
        for lab, D in (('full', [O, A, B]), ('shr', shrunk(O, A, B, R))):
            others = [o['i'] for o in sq if o is not q and inter_area(verts(o), D) > 0]
            v, _ = minus_union_area(D, [Ps[j] for j in others])
            clean = all(tan_tilt(sq[j]) <= R for j in others)
            print(f"{q['i']:2d}{nm} {lab}: area {float(area(D)):.5f} void {float(v):.5f} ratio {float(v/area(D)):.3f} met by {others} {'CLEAN' if clean else ''}")
