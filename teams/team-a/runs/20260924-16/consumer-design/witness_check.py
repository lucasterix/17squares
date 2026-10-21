"""witness_check.py -- exact method-obstruction witness INNER-WIT-78 (Team A run 20260924-16, consumer-design).

Own code, Fractions only.  The pose was found by the labelled float discovery disc_pair_margin.py (model HMAX)
and rationalised; everything below is decided exactly.

Claim checked (COMPUTED_RIGOROUS): two unit squares T0, T1, sign -1, with
   m0 = 388093/1000000 in I_7,  m1 = 502689/1280000 in I_8  (atc-pilot grid),
   centres z0 = (2143266/1000000, 3105171/1000000),  z1 = (1408515/1000000, 2392746/1000000),
satisfy
 W1 tilts in the closed boxes I_7, I_8;
 W2 the cell-0102 typing rows with their own f (C14X B2/B3), hence also the pilot's Z(I) boxes;
 W3 containment in [0,V]^2;
 W4 disjoint interiors (T0 vs T1);
 W5 each T_i is interior-disjoint from every H*_k x H*_l, (k,l) not in H = {(0,1),(1,2)}.
Since every sound inner body of a Fix token lies in H*_k x H*_l (inner_bounds.py IB1), the pair is feasible for
EVERY inner-obstacle extension test that shrinks the tokens to inner bodies over their Fix ranges.
 W6 (consistency, not a claim about packings) each T_i overlaps some Lemma XR rectangle, i.e. violates ATC(a):
    the pair is NOT a T-only-ATC witness and says nothing about the pilot model.
Usage: /opt/homebrew/bin/python3 witness_check.py   -> WITNESS CHECK PASS / FAIL
"""
from fractions import Fraction as Fr

import geom_cd as g
from xr_check import sat_gap

ok = True


def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok = ok and cond


M = [Fr(388093, 1000000), Fr(502689, 1280000)]
Zc = [(Fr(2143266, 1000000), Fr(3105171, 1000000)), (Fr(1408515, 1000000), Fr(2392746, 1000000))]
BOX = [7, 8]

polys = []
for i in range(2):
    lo, hi = g.I(BOX[i])
    check(lo <= M[i] <= hi, "W1 m%d = %s in I_%d = [%s, %s]" % (i, M[i], BOX[i], lo, hi))
    f = g.fval(M[i])
    x, y = Zc[i]
    typ = [x - (g.S + f / 2), g.EX - f / 2 - x, y - (2 * g.S + f / 2), g.EY - f / 2 - y]
    check(min(typ) >= 0, "W2 T%d typing rows hold, min slack %.6f" % (i, float(min(typ))))
    (zx0, zx1), (zy0, zy1) = g.zbox_0102(lo, hi)
    check(zx0 <= x <= zx1 and zy0 <= y <= zy1, "W2 T%d centre in the pilot box Z(I_%d)" % (i, BOX[i]))
    c, a = g.frame(M[i], -1)
    P = g.square_poly(x, y, c, a)
    check(g.inside_box(P, (Fr(0), g.V), (Fr(0), g.V)), "W3 T%d inside [0,V]^2" % i)
    polys.append(P)

check(not g.interiors_meet(polys[0], polys[1]),
      "W4 T0, T1 interiors disjoint (normalised gap %.6f)" % float(abs(sat_gap(polys[0], polys[1])) ** Fr(1, 2)))

toks = [(k, l) for k in range(4) for l in range(4) if (k, l) not in g.H_SI12]
for i in range(2):
    worst = None
    for (k, l) in toks:
        R = g.rect_poly(g.hstar(k), g.hstar(l))
        if g.interiors_meet(polys[i], R):
            check(False, "W5 T%d meets H* box of token %s" % (i, (k, l)))
        v = sat_gap(polys[i], R)
        if worst is None or v < worst[0]:
            worst = (v, (k, l))
    check(worst[0] >= 0, "W5 T%d interior-disjoint from all 14 H* boxes; closest %s, normalised gap %.6f" % (
        i, worst[1], float(worst[0]) ** 0.5))

R = g.xrects(g.H_SI12)
for i in range(2):
    hits = [(tok, ax) for (tok, ax, rx, ry) in R if g.interiors_meet(polys[i], g.rect_poly(rx, ry))]
    check(len(hits) > 0, "W6 T%d overlaps XR rectangles %s (violates ATC(a); consistency only)" % (i, hits))

print("WITNESS CHECK PASS" if ok else "WITNESS CHECK FAIL")
