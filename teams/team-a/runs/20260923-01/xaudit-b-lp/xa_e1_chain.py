"""(1) Exact check that Team B's e1_rational_at_V.json is an admissible packing at
L = V (own code: exact rotations, vertex containment, 136 pairs by the SAT branch
test AND by exact clipping area), compared with archive E1.  (2) Exact facts for
Proposition 9 (5-chain leaf).  (3) Toy two-square statement at L = 19/10 by an
own analytic bound.
Replay: /opt/homebrew/bin/python3 xa_e1_chain.py <e1_rational_at_V.json> <repo>/archive/legacy_workspace/candidate_data.json"""
import sys, json, math
from fractions import Fraction as F
from xa_common import V, rot, w_cs, square_vertices, overlap_area, branches

ok = True
def need(c, m):
    global ok
    if not c:
        ok = False; print("FAIL:", m)

d = json.load(open(sys.argv[1]))
L = F(d["L"]); need(L == V, "L == V")
sq = [((F(s["x"]), F(s["y"])), (F(s["cos"]), F(s["sin"]))) for s in d["squares"]]
need(len(sq) == 17, "17 squares")
minslack = None
for a, cs in sq:
    need(cs[0] ** 2 + cs[1] ** 2 == 1, "exact rotation")
    for (x, y) in square_vertices(a, cs):
        need(0 <= x <= L and 0 <= y <= L, "containment")
        m = min(x, y, L - x, L - y)
        minslack = m if minslack is None else min(minslack, m)
minmargin = None
for i in range(17):
    for j in range(i + 1, 17):
        vals, tau = branches(sq[i][0], sq[i][1], sq[j][0], sq[j][1])
        mv = max(vals)
        need(mv >= 0, "pair %d,%d branch" % (i, j))
        need(overlap_area(square_vertices(*sq[i]), square_vertices(*sq[j])) == 0, "clip %d,%d" % (i, j))
        minmargin = mv if minmargin is None else min(minmargin, mv)
print("E1@V: 17 exact rotations, containment min slack %.3e, min best-branch margin %.3e" % (float(minslack), float(minmargin)))
# fold tilts in degrees (information) and comparison with the archive
arch = json.load(open(sys.argv[2]))
U = F(arch["L"]); 
folds = []
dev = 0.0
for s, (a, cs) in zip(arch["squares"], sq):
    th = math.atan2(float(cs[1]), float(cs[0]))
    f = abs((th + math.pi / 4) % (math.pi / 2) - math.pi / 4)
    folds.append(math.degrees(f))
    xs = (F(s["x"]) - U / 2) * V / U + V / 2; ys = (F(s["y"]) - U / 2) * V / U + V / 2
    dev = max(dev, abs(float(xs - a[0])), abs(float(ys - a[1])))
print("E1@V vs archive E1 scaled by V/U about the centre: max centre deviation %.2e" % dev)
fs = sorted(folds)
print("E1 fold tilts (deg, float, information):", " ".join("%.2f" % x for x in fs))
print("  #fold > 5.186:", sum(x > 5.186 for x in fs), " #fold > 10.74:", sum(x > 10.74 for x in fs))

# (2) chain leaf: w* = (V - sqrt(V^2-16))/2 ; bracket phi* via rational t
def cond(t):
    w = w_cs(*rot(t)); return (V - w) * w >= 4
tl, tu = F(17166331, 250000000), F(2746613, 40000000)
need((not cond(tl)) and cond(tu), "phi* bracket")
print("chain: (V-w)w>=4 fails at t=%s, holds at t=%s ; phi* in (%.5f, %.5f) deg" % (tl, tu,
      math.degrees(2 * math.atan(float(tl))), math.degrees(2 * math.atan(float(tu)))))
# witness at t = 1/4, all 5 squares pairwise interior-disjoint and contained
c, s = rot(F(1, 4)); w = c + s
pts = [(w / 2 + F(r) / w, w / 2 + F(r) / w) for r in range(5)]
need((c, s) == (F(15, 17), F(8, 17)), "t=1/4 rotation")
for p in pts:
    for (x, y) in square_vertices(p, (c, s)):
        need(0 <= x <= V and 0 <= y <= V, "chain containment")
for i in range(5):
    for j in range(i + 1, 5):
        need(overlap_area(square_vertices(pts[i], (c, s)), square_vertices(pts[j], (c, s))) == 0, "chain disjoint")
    if i < 4:
        need(c * (pts[i+1][0]-pts[i][0]) + s * (pts[i+1][1]-pts[i][1]) == 1, "chain row tight")
print("chain witness t=1/4: (V-w)w =", (V - w) * w, ">= 4; 5 squares contained, interior-disjoint")

# (3) toy: for any two squares in [0,L]^2 and n = e_k(theta_i): |<n,d>| <= (L-(wi+wj)/2) wi
#     <= (L-1/2-wi/2) wi <= (L-1/2)^2/2 (max at wi = L-1/2) ; tau >= 1.  At L = 19/10: 49/50 < 1
Lt = F(19, 10)
need((Lt - F(1, 2)) ** 2 / 2 < 1, "toy")
print("toy two squares in [0,19/10]^2: max |<n,d>| <= (L-1/2)^2/2 =", (Lt - F(1, 2)) ** 2 / 2, "< 1 <= tau")
print("XA E1/CHAIN/TOY CHECK", "PASS" if ok else "FAIL")
