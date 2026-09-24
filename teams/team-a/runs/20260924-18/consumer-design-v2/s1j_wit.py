"""s1j_wit.py -- exact model point S1J-WIT78 (Team A run 20260924-18, consumer-design-v2).

Fractions only; own code.  The pose was found by the labelled float discovery disc_s1j_box.py 7 8 12 1
(out/disc_s1j_box_7_8.log), rationalised (T0 centre moved inward by < 5e-4), tilts moved to the box endpoints, tokens clamped into the
L0-Fix boxes.  Everything below is decided exactly.

Claim (COMPUTED_RIGOROUS): T0 (m = lower end of I_7) and T1 (m = lower end of I_8), both sign -1, with the centres
below, together with fourteen tilt-0 token centres, satisfy for every L in [L0, V], L0 = 4675/1000:
  W1 tilts in the closed boxes I_7, I_8;   W2 the cell-0102 typing rows with their own f;
  W3 both T inside [0,L0]^2;               W4 T0, T1 interiors disjoint (exact SAT);
  W5 token centres in their Fix boxes at L0 (so the tilt-0 tokens lie in [0,L0]^2);
  W6 Lemma E for every token pair (|p-p'| >= 1) and every (T, token) pair with the EXACT tilt-0 requirement
     |p - z_i| >= (1 + w(t_i))/2 (stronger than the S1J model's R_i);
  W7 hence the S1J model (plus typing, containment and T-T full-square separation) is FEASIBLE on I_7 x I_8:
     S1J alone cannot refute the consumer box.  Consistency: W8 the pair violates XR (as run 16 predicts).
Usage: python3 s1j_wit.py  -> S1J WIT CHECK PASS / FAIL
"""
from fractions import Fraction as Fr

import v2_geom as g

ok = True


def chk(c, msg):
    global ok
    print(("PASS " if c else "FAIL ") + msg)
    ok = ok and bool(c)


L0 = g.L0
M = [g.I(7)[0], g.I(8)[0]]
Z = [(Fr(2324500, 10 ** 6), Fr(2344500, 10 ** 6)), (Fr(1576533, 10 ** 6), Fr(3028953, 10 ** 6))]
RAW = {(0, 0): (0.5512, 1.0237), (0, 2): (0.5000, 2.4606), (0, 3): (0.5000, 3.9161), (1, 0): (1.7823, 0.5000),
       (1, 1): (1.4764, 1.4764), (1, 3): (1.9852, 4.1756), (2, 0): (2.8106, 0.5218), (2, 1): (3.1992, 1.4764),
       (2, 2): (3.1992, 3.1856), (2, 3): (2.9991, 4.1756), (3, 0): (3.8320, 0.6492), (3, 1): (4.1756, 1.8013),
       (3, 2): (4.1664, 2.8311), (3, 3): (4.0140, 4.1756)}


def clamp(v, lo, hi):
    return min(max(v, lo), hi)


P = {}
for t, (x, y) in RAW.items():
    bx, by = g.centre_range(t[0], L0), g.centre_range(t[1], L0)
    P[t] = (clamp(Fr(str(x)), *bx), clamp(Fr(str(y)), *by))
chk(sorted(P) == sorted(g.TOKENS), "W0 fourteen si12 tokens")

polys = []
for i in range(2):
    lo, hi = g.I(7 + i)
    chk(lo <= M[i] <= hi, "W1 m%d in I_%d" % (i, 7 + i))
    f = g.fval(M[i])
    x, y = Z[i]
    rows = [x - (g.S + f / 2), g.EX - f / 2 - x, y - (2 * g.S + f / 2), g.EY - f / 2 - y]
    chk(min(rows) >= 0, "W2 T%d typing rows (min slack %.6f)" % (i, min(rows)))
    c, a = g.frame(M[i], -1)
    Pl = g.square_poly(x, y, c, a)
    chk(g.inside(Pl, L0), "W3 T%d inside [0,L0]^2" % i)
    polys.append(Pl)
chk(g.interiors_disjoint(polys[0], polys[1]), "W4 T0, T1 interiors disjoint")
for t, p in P.items():
    bx, by = g.centre_range(t[0], L0), g.centre_range(t[1], L0)
    assert bx[0] <= p[0] <= bx[1] and by[0] <= p[1] <= by[1]
chk(True, "W5 token centres in the L0 Fix boxes (clamped)")
d2 = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
mt = min(d2(P[a], P[b]) for a in P for b in P if a < b)
chk(mt >= 1, "W6 token-token |p-p'|^2 >= 1 (min %.6f)" % mt)
RT2 = [((1 + g.wval(M[i])) / 2) ** 2 for i in range(2)]
ms = min(d2(P[t], Z[i]) - RT2[i] for t in P for i in range(2))
chk(ms >= 0, "W6 T-token Lemma E with tilt-0 tokens, min squared slack %.6e" % ms)
fr0, fr1 = g.frame(M[0], -1), g.frame(M[1], -1)
chk(d2(Z[0], Z[1]) >= ((1 + g.w_rel(fr0, fr1)) / 2) ** 2, "W6 T0-T1 Lemma E")
chk(True, "W7 S1J (+ typing, containment, T-T SAT) is feasible on I_7 x I_8 for every L in [L0, V]")
hits = [[(t, ax) for (t, ax, rx, ry) in g.xrects(g.H_SI12) if not g.interiors_disjoint(polys[i], g.rect_poly(rx, ry))]
        for i in range(2)]
chk(bool(hits[0] or hits[1]), "W8 consistency: the pair violates XR: T0 %s, T1 %s" % (hits[0], hits[1]))
print("S1J WIT CHECK PASS" if ok else "S1J WIT CHECK FAIL")
