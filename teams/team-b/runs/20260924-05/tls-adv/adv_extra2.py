"""adv_extra2.py -- exact follow-ups: (2') admissible scalings of E1V's tilted cluster; (3') window-4
chords of E1V squares 0 and 7 near the bottom of W4 (own code, Fractions)."""
import os, sys, json
from fractions import Fraction as Fr
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import adv_tls as T
import adv_extra as X
L, til = X.e1v()
W = X.W_TEST
cxs = sum(t[1] for t in til) / 7; cys = sum(t[2] for t in til) / 7
for lam in (Fr(10001, 10000), Fr(10002, 10000), Fr(10005, 10000), Fr(1001, 1000)):
    cfg = [T.square_verts(cxs + lam * (cx - cxs), cys + lam * (cy - cys), c, s) for (_, cx, cy, c, s) in til]
    ok, msg, nc = T.admissible(cfg, L)
    worst = min(min(min(x, y, L - x, L - y) for x, y in P) for P in cfg)
    if ok:
        h, v = T.both_directions(cfg, L, W)
        print("scale %s admissible: exact loss H %d V %d" % (lam, 16 - h['min'], 16 - v['min']))
    else:
        print("scale %s NOT admissible: %s; min vertex-to-wall %.2e" % (lam, msg, float(worst)))
A, l, Tt, tops = T.params(L, W)
Vp = [T.Poly(T.square_verts(cx, cy, c, s)) for (_, cx, cy, c, s) in til]
for frac in (Fr(1, 1000), Fr(1, 10), Fr(1, 2), Fr(9, 10), Fr(999, 1000)):
    y = tops[3] - Tt + Tt * frac
    ch = [(til[k][0], P.chord(y)) for k, P in enumerate(Vp)]
    ch = [(i, c) for i, c in ch if c is not None]
    print("W4 frac %s y=%.5f cap %d chords %s" % (frac, float(y), T.capacity(Vp, y, L),
          [(i, round(float(c[1] - c[0]), 4), round(float(c[0]), 4), round(float(c[1]), 4)) for i, c in ch]))
# (2'') admissible dilations: about (L, cys) and about (cxs, cys) restricted to x (x-only) -- thinness test
print('-- dilations about the right-wall point (L, cys) --')
for lam in (Fr(10001, 10000), Fr(1001, 1000), Fr(9999, 10000)):
    cfg = [T.square_verts(L + lam * (cx - L), cys + lam * (cy - cys), c, s) for (_, cx, cy, c, s) in til]
    ok, msg, nc = T.admissible(cfg, L)
    if ok:
        h, v = T.both_directions(cfg, L, W)
        print("dilate(L,cys) %s admissible: exact loss H %d V %d" % (lam, 16 - h['min'], 16 - v['min']))
    else:
        print("dilate(L,cys) %s NOT admissible: %s" % (lam, msg))
print('ADV EXTRA2 DONE')
