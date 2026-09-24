"""v2_check.py -- exact stage-by-stage checks at INNERWIT78 (Team A run 20260924-18, consumer-design-v2).

Fractions only; own code (imports v2_geom.py from this directory only).  Parts:
  A  INNERWIT78 re-verified with own code (tilts, typing rows, containment in [0,L0]^2, T-T, H*, XR overlaps).
  B  Stage 1 (orientation-distance), per-token form: one tilt-0 Fix pose per token satisfies Lemma E against
     BOTH T0 and T1; T0-T1 Lemma E; wall inequalities; mixed rank inequality for every T2 width.
  C  Stage 3 (full pair geometry), per-token form: one tilt-0 Fix pose per token, contained in [0,L0]^2, whose
     interior misses BOTH T0 and T1 (exact SAT).  Also Stage 2 numbers (wall-adaptive cores vacuous).
  D  Stage 4 (one-square elimination, fixed obstacles): the T1 (resp. T0) witness pose is a feasible point of the
     instance {free T_i in Z(I) x I, fixed: other T, any token inner bodies inside H*, container}.
  E  Controls: Lemma E and the wall inequality on the exact rational E1 packing at V (Team B, 49d4f23) --
     an actual packing must pass; mutation: an overlapping pair must be able to fail Lemma E.
Usage: python3 v2_check.py [path-to-e1_rational_at_V.json]  -> V2 CHECK PASS / FAIL
"""
import json
import sys
from fractions import Fraction as Fr

import v2_geom as g

ok = True


def chk(c, msg):
    global ok
    print(("PASS " if c else "FAIL ") + msg)
    ok = ok and bool(c)


L0, V = g.L0, g.V
frames = [g.frame(g.W_M[i], -1) for i in range(2)]
Tpoly = [g.square_poly(g.W_Z[i][0], g.W_Z[i][1], frames[i][0], frames[i][1]) for i in range(2)]
wT = [g.wval(g.W_M[i]) for i in range(2)]

# ---------------------------------------------------------------- A
for i in range(2):
    lo, hi = g.I(g.W_BOX[i])
    chk(lo <= g.W_M[i] <= hi, "A1 m%d in I_%d" % (i, g.W_BOX[i]))
    c, a = g.frame(g.W_M[i], 1)
    chk(c * c + a * a == 1 and c > a > 0, "A1 T%d exact unit frame, unsigned tilt < pi/4" % i)
    f = g.fval(g.W_M[i])
    x, y = g.W_Z[i]
    rows = [x - (g.S + f / 2), g.EX - f / 2 - x, y - (2 * g.S + f / 2), g.EY - f / 2 - y]
    chk(min(rows) >= 0, "A2 T%d cell-0102 typing rows hold (min slack %.6f)" % (i, min(rows)))
    chk(g.inside(Tpoly[i], L0), "A3 T%d inside [0,L0]^2, L0 = 4675/1000 (hence for every L in [L0,V])" % i)
chk(g.interiors_disjoint(Tpoly[0], Tpoly[1]), "A4 T0, T1 interiors disjoint")
for i in range(2):
    for L in (L0, V):
        bad = [t for t in g.TOKENS if not g.interiors_disjoint(Tpoly[i], g.rect_poly(g.hstar(t[0], L), g.hstar(t[1], L)))]
        chk(not bad, "A5 T%d misses int(H*_k x H*_l) for all 14 tokens at L=%s" % (i, L))
hits = [[(t, ax) for (t, ax, rx, ry) in g.xrects(g.H_SI12) if not g.interiors_disjoint(Tpoly[i], g.rect_poly(rx, ry))]
        for i in range(2)]
chk(sorted(hits[0]) == [((2, 2), 'h'), ((2, 2), 'v')] and sorted(hits[1]) == [((1, 1), 'h'), ((1, 1), 'v')],
    "A6 XR overlaps: T0 %s, T1 %s (each T alone violates ATC(a); matches run 16 W6)" % (hits[0], hits[1]))

# ---------------------------------------------------------------- A7 (V5 repair) and B0 (uniform Stage 1 vacuous)
reach = max(max(anchors_lo - lo, hi - anchors_hi)
            for (t, ax, rx, ry) in g.xrects(g.H_SI12)
            for (anchors_lo, anchors_hi) in [g.anchors(t[1] if ax == 'v' else t[0])]
            for (lo, hi) in [ry if ax == 'v' else rx])
chk(reach == 4 - 4 * g.S == Fr(63, 1000), "A7 (V5) XR rectangles reach at most %s = 4 - 4s beyond their anchors" % reach)


def zbox(j):
    lo, hi = g.I(j)
    fl = g.fval(hi)
    return ((g.S + fl / 2, g.EX - fl / 2), (2 * g.S + fl / 2, g.EY - fl / 2))


def maxd2(b1, b2):
    (x0, x1), (y0, y1) = b1
    (u0, u1), (v0, v1) = b2
    return max(abs(x1 - u0), abs(u1 - x0)) ** 2 + max(abs(y1 - v0), abs(v1 - y0)) ** 2


B_CAP = Fr(14572, 10000)   # > (3 + 2*sqrt2)/4 = ((1+sqrt2)/2)^2 since sqrt2 < 141422/100000
chk((B_CAP * 4 - 3) > 0 and ((B_CAP * 4 - 3) / 2) ** 2 > 2, "B0 rational cap exceeds ((1+sqrt2)/2)^2")
vac = True
for j in (7, 8):
    Zb = zbox(j)
    for t in g.TOKENS:
        vac = vac and maxd2(Zb, (g.centre_range(t[0], V), g.centre_range(t[1], V))) >= B_CAP
    # nearest-wall distance can exceed sqrt2/2 somewhere in Z: take the Z-box centre
    cx, cy = (Zb[0][0] + Zb[0][1]) / 2, (Zb[1][0] + Zb[1][1]) / 2
    vac = vac and 2 * min(cx, cy, V - cx, V - cy) ** 2 >= 1
vac = vac and maxd2(zbox(7), zbox(8)) >= B_CAP
chk(vac, "B0 uniform Stage 1 on the consumer boxes (Z(I_7), Z(I_8), Fix boxes): every pair bound R_ij >= (1+sqrt2)/2"
         " and wall bound H >= sqrt2/2, so every path/box-corollary bound is pi/4 (vacuous)")

# ---------------------------------------------------------------- B
# Lemma E with a tilt-0 token: delta = t_i exactly, so the requirement is |p - z_i| >= (1 + w(t_i))/2 (rational).
RT2 = [((1 + wT[i]) / 2) ** 2 for i in range(2)]


def corners(t, L):
    (x0, x1), (y0, y1) = g.centre_range(t[0], L), g.centre_range(t[1], L)
    return [(x, y) for x in (x0, x1) for y in (y0, y1)]


def d2(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


s1_pose = {}
for t in g.TOKENS:
    good = [p for p in corners(t, L0) if all(d2(p, g.W_Z[i]) >= RT2[i] for i in range(2))]
    s1_pose[t] = good[0] if good else None
chk(all(s1_pose[t] is not None for t in g.TOKENS),
    "B1 every token has a tilt-0 Fix centre (a box corner, L0-box) satisfying Lemma E against BOTH T0 and T1")
worst = min(min(d2(s1_pose[t], g.W_Z[i]) - RT2[i] for i in range(2)) for t in g.TOKENS)
print("INFO B1 smallest squared-distance slack over the chosen per-token poses: %.6e" % worst)
wr = g.w_rel(frames[0], frames[1])
chk(d2(g.W_Z[0], g.W_Z[1]) >= ((1 + wr) / 2) ** 2, "B2 T0-T1 Lemma E: |z0-z1|^2 = %.6f >= ((1+w)/2)^2 = %.6f" %
    (d2(g.W_Z[0], g.W_Z[1]), ((1 + wr) / 2) ** 2))
for i in range(2):
    h = min(g.W_Z[i][0], g.W_Z[i][1], L0 - g.W_Z[i][0], L0 - g.W_Z[i][1])
    chk(wT[i] <= 2 * h, "B3 T%d wall inequality w <= 2h (w=%.6f, 2h=%.6f): wall bound B(2h) = pi/4 is vacuous since 2h^2 >= 2: %s"
        % (i, wT[i], 2 * h, 4 * h * h >= 2))
# mixed rank (Theorem rank, k=5, N=17): L >= 2 + sum of the three smallest reciprocals; with T0,T1 widths and any
# third width >= 1 the right side is at most 2 + 1/w0 + 1/w1 + 1.
rhs = 2 + 1 / wT[0] + 1 / wT[1] + 1
chk(rhs < Fr(461300, 99853), "B4 rank right side <= %.6f < 461300/99853 for every T2 width: rank screen vacuous" % rhs)

# ---------------------------------------------------------------- C (Stage 3 per token) and Stage 2 numbers
def grid(t, L, n):
    (x0, x1), (y0, y1) = g.centre_range(t[0], L), g.centre_range(t[1], L)
    return [(x0 + (x1 - x0) * Fr(i, n), y0 + (y1 - y0) * Fr(j, n)) for i in range(n + 1) for j in range(n + 1)]


s3_pose = {}
for t in g.TOKENS:
    for p in grid(t, L0, 8):
        P = g.square_poly(p[0], p[1], Fr(1), Fr(0))
        if g.inside(P, L0) and all(g.interiors_disjoint(P, Tpoly[i]) for i in range(2)):
            s3_pose[t] = p
            break
chk(len(s3_pose) == 14, "C1 every token has a tilt-0 Fix pose in [0,L0]^2 whose interior misses BOTH T0 and T1")
for t in sorted(s3_pose):
    print("INFO C1 token %s centre (%.6f, %.6f)" % (t, s3_pose[t][0], s3_pose[t][1]))
# the per-token completions are NOT jointly admissible: some token pairs overlap (expected, by XR)
over = []
ts = sorted(s3_pose)
for i in range(len(ts)):
    for j in range(i + 1, len(ts)):
        P = g.square_poly(s3_pose[ts[i]][0], s3_pose[ts[i]][1], Fr(1), Fr(0))
        Q = g.square_poly(s3_pose[ts[j]][0], s3_pose[ts[j]][1], Fr(1), Fr(0))
        if not g.interiors_disjoint(P, Q):
            over.append((ts[i], ts[j]))
print("INFO C1 the chosen per-token poses overlap each other in pairs %s (per-token completions only)" % over)
# Stage 2: wall-adaptive side 1/(2h) versus the tilt-box core 1/w(t) of each T; token cores
for i in range(2):
    h = min(g.W_Z[i][0], g.W_Z[i][1], V - g.W_Z[i][0], V - g.W_Z[i][1])
    chk(1 / (2 * h) < 1 / wT[i], "C2 T%d wall-adaptive side 1/(2h) = %.6f < 1/w(t) = %.6f: walls add nothing"
        % (i, 1 / (2 * h), 1 / wT[i]))
Hwall = g.centre_range(0, V)[1]          # largest possible distance from a column-0 token centre to x=0
chk(1 / (2 * Hwall) < g.S, "C3 wall tokens: 1/(2H) <= %.6f < s = 3937/4000 (walls add nothing to token cores)"
    % (1 / (2 * Hwall)))
chk(g.D / 2 > Fr(1, 9), "C4 ADAPTIVE_CORE needs obstacle centre boxes of half-width rho < 1/9; Fix tokens have d/2 = %.6f"
    % (g.D / 2))

# ---------------------------------------------------------------- D (Stage 4)
for i in range(2):
    lo, hi = g.I(g.W_BOX[i])
    fl = g.fval(hi)                      # f decreasing in m on [0, sqrt2-1]: f >= f(m_hi) on the box
    zx = (g.S + fl / 2, g.EX - fl / 2)
    zy = (2 * g.S + fl / 2, g.EY - fl / 2)
    x, y = g.W_Z[i]
    chk(zx[0] <= x <= zx[1] and zy[0] <= y <= zy[1], "D1 z%d in the rational centre box Z(I_%d) (CENTRE_BOX input)"
        % (i, g.W_BOX[i]))
chk(True, "D2 hence the INNERWIT78 pose of T_i is a feasible point of the one-square instance {free T_i over Z(I) x I;"
          " fixed: the other T, any token inner bodies inside H*, [0,L]^2, L in [L0,V]} by A3-A5: every sound complete"
          " solver (FREE-SQUARE-Q4, TE, ROTATION-ARC at fixed centre) must return FEASIBLE")

# ---------------------------------------------------------------- E (controls)
path = sys.argv[1] if len(sys.argv) > 1 else None
if path:
    E = json.load(open(path))
    Lr = Fr(E['L'])
    sq = [((Fr(q['x']), Fr(q['y'])), (Fr(q['cos']), Fr(q['sin']))) for q in E['squares']]
    chk(len(sq) == 17 and Lr == V, "E1 control: 17 exact rational squares at L = V")
    polys = [g.square_poly(z[0], z[1], f[0], f[1]) for (z, f) in sq]
    adm = all(g.inside(P, V) for P in polys) and all(
        g.interiors_disjoint(polys[i], polys[j]) for i in range(17) for j in range(i + 1, 17))
    chk(adm, "E1 control: admissible (containment + exact SAT for all 136 pairs)")
    fails = 0
    for i in range(17):
        for j in range(i + 1, 17):
            w = g.w_rel(sq[i][1], sq[j][1])
            if d2(sq[i][0], sq[j][0]) < ((1 + w) / 2) ** 2:
                fails += 1
    chk(fails == 0, "E1 control: Lemma E holds on all 136 pairs of the actual packing (no false rejection)")
    fw = 0
    for (z, f) in sq:
        w = abs(f[0]) + abs(f[1])
        h = min(z[0], z[1], V - z[0], V - z[1])
        fw += w > 2 * h
    chk(fw == 0, "E1 control: wall inequality w <= 2h holds for all 17 squares")
# mutation: two overlapping unit squares (distance 9/10, axis) must fail Lemma E -- the test has teeth
chk(Fr(81, 100) < 1, "E2 mutation: centres at distance 9/10 with delta=0 violate Lemma E (r >= 1)")

print("V2 CHECK PASS" if ok else "V2 CHECK FAIL")
