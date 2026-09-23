#!/opt/homebrew/bin/python3
"""wp147-merge: kernel-free exact SPOT CHECK of property (a) of the 147/32 certificate.

SAMPLING, NOT COVERAGE. Deterministic pseudo-random admissible placements of a CLOSED unit square in
[0,L']^2 with exact rational centre (denominator 2^24) and exact Pythagorean rotation (cos,sin) =
(a,b)/c, over the FULL square and angles in [0, pi/2) (no D4 reduction used), plus placements inside
the top boxes of the five smallest-slack tasks. Each weight is computed exactly with integer
arithmetic (closed square: boundary points count). Any placement with weight < W0 would be a
certified counterexample to property (a). For placements inside a CLOSED task box the kernel's
recorded slack implies weight >= W0 + (task min slack); that is also tested.
Imports nothing from wp_indep.py or wp_verify.py.
Run from the worktree root: /opt/homebrew/bin/python3 <this file>
"""
import random
from math import gcd
from fractions import Fraction as Fr

CERT = "teams/team-a/runs/20260923-02/wp147-merge/inputs/WP_L1176_256.txt"
toks = [int(t) for t in open(CERT).read().split()]
K, Lint, W0, n = toks[:4]
P = [tuple(toks[4 + 3 * i:7 + 3 * i]) for i in range(n)]
E = 10                       # centre denominator 2^(K+E)
D = K + E
ONE = 1 << D
PX = [(x << E, y << E, w) for (x, y, w) in P]
LD = Lint << E               # L' at scale 2^D

# Pythagorean triples a >= b >= 0 (angles in [0, pi/4]); variant (b,a) gives [pi/4, pi/2)
trip = [(1, 0, 1)]
for p in range(2, 260):
    for q in range(1, p):
        if (p - q) % 2 == 1 and gcd(p, q) == 1:
            a, b, c = p * p - q * q, 2 * p * q, p * p + q * q
            trip.append((max(a, b), min(a, b), c))
trip = sorted(set(trip), key=lambda t: Fr(t[1], t[0]))


def weight(CX, CY, a, b, c):
    lim = c * ONE            # |d.u| <= 1/2  <=>  2|dx a + dy b| <= c 2^D
    R = (3 * ONE) // 4       # prefilter: points farther than 0.75 in sup norm are outside
    tot = 0
    for (x, y, w) in PX:
        dx = x - CX; dy = y - CY
        if dx > R or -dx > R or dy > R or -dy > R:
            continue
        if 2 * abs(dx * a + dy * b) <= lim and 2 * abs(-dx * b + dy * a) <= lim:
            tot += w
    return tot


def admissible(CX, CY, a, b, c):
    # cos, sin >= 0: half-extent (a+b)/(2c) in x and y; need h <= c_x, c_y <= L'-h
    h2 = (a + b) * ONE       # 2c * h at scale 2^D
    return all(2 * c * v >= h2 for v in (CX, CY, LD - CX, LD - CY))


rng = random.Random(20260923)
worst = None
count = 0
bad = []
# (1) global random placements, full square, angles in [0, pi/2)
for _ in range(12000):
    a, b, c = rng.choice(trip)
    if rng.random() < 0.5:
        a, b = b, a
    h = Fr((a + b), 2 * c)
    lo = int(h * ONE) + 1
    CX = rng.randint(lo, LD - lo); CY = rng.randint(lo, LD - lo)
    if not admissible(CX, CY, a, b, c):
        continue
    wt = weight(CX, CY, a, b, c); count += 1
    if worst is None or wt < worst[0]:
        worst = (wt, CX, CY, a, b, c)
    if wt < W0:
        bad.append((wt, CX, CY, a, b, c))
print("global random: %d admissible placements, min weight %d = W0 + %d" % (count, worst[0], worst[0] - W0))

# (2) placements inside the top boxes of the smallest-slack tasks (grid of KERNEL.txt sec. 4)
S = K + 36; T = 48; lo_ = 1 << (S - 1); hi_ = Lint << 35; TT = 1 << T
bx = [lo_ + ((hi_ - lo_) * i) // 20 for i in range(21)]
bm = [(TT * i) // 8 for i in range(9)]
for task, slack in [(1366, 166), (1525, 1114), (728, 1185), (1902, 1329), (1907, 2062)]:
    ix, rem = divmod(task, 160); iy, im = divmod(rem, 8)
    x0, x1 = Fr(bx[ix], 1 << S), Fr(bx[ix + 1], 1 << S)
    y0, y1 = Fr(bx[iy], 1 << S), Fr(bx[iy + 1], 1 << S)
    m0, m1 = Fr(bm[im], TT), Fr(bm[im + 1], TT)
    tr = [t for t in trip if m0 <= Fr(t[1], t[0]) <= m1]
    got = 0; mn = None
    for _ in range(3000):
        if not tr:
            break
        a, b, c = rng.choice(tr)
        fx = x0 + (x1 - x0) * Fr(rng.randint(0, 1 << 20), 1 << 20)
        fy = y0 + (y1 - y0) * Fr(rng.randint(0, 1 << 20), 1 << 20)
        # round the centre to the 2^-D lattice INSIDE the box
        CX = -((-fx.numerator * ONE) // fx.denominator); CY = -((-fy.numerator * ONE) // fy.denominator)
        if not (x0 <= Fr(CX, ONE) <= x1 and y0 <= Fr(CY, ONE) <= y1):
            continue
        if not admissible(CX, CY, a, b, c):
            continue
        wt = weight(CX, CY, a, b, c); got += 1
        mn = wt if mn is None else min(mn, wt)
        if wt < W0 + slack:
            bad.append(("task", task, wt, CX, CY, a, b, c))
    print("task %d box: slopes in [%s,%s] with %d triples; %d admissible placements; min weight %s (needs >= W0+%d)" % (
        task, float(m0), float(m1), len(tr), got, "n/a" if mn is None else "W0 + %d" % (mn - W0), slack))
print("violations:", len(bad))
for v in bad[:5]:
    print("  ", v)
print("SPOT CHECK:", "PASS (sampling only, no coverage claim)" if not bad else "FAIL - see violations")
