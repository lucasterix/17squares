"""Independent exact checks of CM9X Task 1(a),(b), Theorem A constants and the Lemma AX
sharpness packing (adversary cm9-evade-adv).  Exact Fractions only (floats only printed).

Replay (repository root):  python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_task1.py
Expected last line: ADV TASK1: ALL EXACT CHECKS PASS
"""
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import Sq, W, V, K, chord_axis, four_probe_mass, cm9_probes, phi, sat_overlap, contained, ffmt

FAILS = []


def ok(cond, msg):
    print(('PASS ' if cond else 'FAIL ') + msg)
    if not cond:
        FAILS.append(msg)


b, q, B, sigma, G, w0, D, T, E = (K[k] for k in ('b', 'q', 'B', 'sigma', 'G', 'w0', 'D', 'T', 'E'))

# ---- sqrt2 and pi enclosures (exact) ----
S2lo, S2hi = F(14142135623730950, 10 ** 16), F(14142135623730951, 10 ** 16)
ok(S2lo ** 2 < 2 < S2hi ** 2, 'sqrt2 enclosure')


def atan_bounds(x, n):
    """alternating series for atan(x), 0<x<1: partial sums bracket atan(x)."""
    s, terms = F(0), []
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        terms.append(s)
    return min(terms[-1], terms[-2]), max(terms[-1], terms[-2])


a5 = atan_bounds(F(1, 5), 20)
a239 = atan_bounds(F(1, 239), 8)
PIlo = 16 * a5[0] - 4 * a239[1]
PIhi = 16 * a5[1] - 4 * a239[0]
ok(F(314159265, 10 ** 8) < PIlo < PIhi < F(314159266, 10 ** 8), 'pi enclosure by Machin (alternating bounds)')

# ---- constants ----
Gout = V - 1 - 2 * b - q
Gmid = (V - 2 - b) / 2
ok(Gout == F(17186785081, 18312000000), 'G_out = 17186785081/18312000000')
ok(Gmid == F(10311121, 11445000), 'G_mid = 10311121/11445000')
ok(sigma == F(42136531, 774700625) and F(5439, 10 ** 5) < sigma < F(5440, 10 ** 5), 'sigma value and (0.05439,0.05440)')
ok(2 * (1 - q) == F(83529, 4000000), '2(1-q) = 83529/4000000')
# W+ = 1 + sqrt(83529)/2000 ; W+ - W = (sqrt(83529)-289)/2000 in (6.9e-6, 7.0e-6)
ok((289 + F(138, 10000)) ** 2 < 83529 < (289 + F(139, 10000)) ** 2 and W == 1 + F(289, 2000),
   'W+ - W = (sqrt(83529)-289)/2000 in (6.90e-6, 6.95e-6)')
# consecutive-cell minimum and hypotheses of Thm1(ii)
ok(1 + 2 * b - q > S2hi and 1 + b > 1 + 2 * b - q, 'consecutive cells >= 1+2b-q > sqrt2')
ok(q < 1 and Gout < 1 and Gmid < 1 and Gmid < Gout, 'all cells <= 1, G_mid < G_out')

# ---- Task 1(a): wall instance 987/12500 ----
z = Sq(F(987, 12500), 0, 2)
w = z.w
ok((w - 1) ** 2 > 2 * (1 - q) and w > W, 'tau=987/12500 has width above W+')
zw = Sq(F(987, 12500), w / 2, 2)  # touching the left wall
pr = [q, 1 + b, 1 + 2 * b, V - q]  # any CM9-type layout: q1 >= 1+b
M = four_probe_mass(zw, pr)
ok(M == phi(w, q) and M < 1 and M > F(99995, 100000), f'wall instance M = Phi_w(q) = {ffmt(M, 7)} < 1')
# 45-degree deficit
ok(F(150690, 10 ** 6) < 2 * q + 1 - 2 * S2hi and 2 * q + 1 - 2 * S2lo < F(150691, 10 ** 6), '2q+1-2sqrt2 in (0.150690,0.150691)')
z12 = Sq(F(12, 29), 0, 2)
ok(z12.w == F(1393, 985), '12/29 width 1393/985')
M12 = four_probe_mass(Sq(F(12, 29), z12.w / 2, 2), pr)
ok(M12 == phi(z12.w, q), f'12/29 at wall: M = Phi_(1393/985)(q) = {ffmt(M12, 6)}, deficit {ffmt(1 - M12, 6)}')
# outer and middle cells
ok(2 * (1 - Gout) > F(35056, 10 ** 5) ** 2, 'outer deficit needs w > 1 + sqrt(2(1-G_out)) > 1.35056')
ok(F(48679, 10 ** 6) < 2 * Gout + 1 - 2 * S2hi and 2 * Gout + 1 - 2 * S2lo < F(48680, 10 ** 6) and F(48680, 10 ** 6) < sigma,
   '2G_out+1-2sqrt2 in (0.048679,0.048680) < sigma')
ok(2 * Gmid + 1 - 2 * S2lo < F(-265, 10 ** 4), '2G_mid+1-2sqrt2 < -0.0265')
ok(2 * F(48679, 10 ** 6) > sigma, 'two outer deficits can exceed sigma')

# ---- Theorem 1: exact random tests ----
rng = random.Random(20260923)


def rand_frac(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rng.randint(0, den), den)


def exact_min_mass(tau, probes):
    """exact min over admissible centres p in [w/2, V-w/2] of the four-probe mass (y irrelevant)."""
    z0 = Sq(tau, 0, 2)
    w, c, s = z0.w, max(abs(z0.c), abs(z0.s)), min(abs(z0.c), abs(z0.s))
    pts = {w / 2, V - w / 2}
    for pj in probes:
        for o in ((c - s) / 2, w / 2):
            for sg in (1, -1):
                t = pj + sg * o
                if w / 2 <= t <= V - w / 2:
                    pts.add(t)
    best = None
    for p in sorted(pts):
        m = four_probe_mass(Sq(tau, p, 2), probes)
        best = m if best is None or m < best else best
    # affinity sanity at midpoints
    sp = sorted(pts)
    for a_, b_ in zip(sp, sp[1:]):
        ma = four_probe_mass(Sq(tau, a_, 2), probes)
        mb = four_probe_mass(Sq(tau, b_, 2), probes)
        mm = four_probe_mass(Sq(tau, (a_ + b_) / 2, 2), probes)
        assert 2 * mm == ma + mb
    return best, w


n_inst = n_attained = n_rand = 0
layout_ok = True
for trial in range(60):
    xs = [rand_frac(0, 1) for _ in range(3)]
    sx = sum(xs)
    if sx > 1:
        xs = [x / sx for x in xs]
    bs = [b + x * (V - 2 - 3 * b) for x in xs]   # narrow pinned boxes in [b, G], sum <= V-2
    assert all(b <= bb_ <= G for bb_ in bs) and sum(bs) <= V - 2
    slack = V - 2 - sum(bs)
    cuts = sorted(rand_frac(0, 1) for _ in range(3))
    e = [slack * x for x in (cuts[0], cuts[1] - cuts[0], cuts[2] - cuts[1])]
    u1 = 1 + e[0] + bs[0] / 2
    u2 = u1 + (bs[0] + bs[1]) / 2 + e[1]
    u3 = u2 + (bs[1] + bs[2]) / 2 + e[2]
    assert u3 <= V - 1 - bs[2] / 2
    pr = cm9_probes(u1, u2, u3)
    cells = [pr[0], pr[1] - pr[0], pr[2] - pr[1], pr[3] - pr[2], V - pr[3]]
    layout_ok &= (cells[1] <= Gout and cells[3] <= Gout and cells[2] <= Gmid and
                  all(cells[k] + cells[k + 1] >= 1 + 2 * b - q for k in range(4)))
    for tau in (F(1, 100), F(7, 100), F(79, 1000), F(1, 10), F(15, 100), F(2, 10), F(3, 10), F(4, 10), F(12, 29)):
        m, w = exact_min_mass(tau, pr)
        mu = min(phi(w, g) for g in cells)
        n_inst += 1
        if mu < 1:
            ok_ = (m == mu)
            n_attained += 1
        else:
            ok_ = (m >= 1)
        if not ok_:
            FAILS.append(f'Thm1(ii) trial {trial} tau {tau}: min {m} mu {mu}')
ok(layout_ok, 'random CM9 layouts (narrow pinned): G1,G3<=G_out, G2<=G_mid, consecutive >= 1+2b-q')
ok(not any(f.startswith('Thm1(ii)') for f in FAILS), f'Thm1(ii): exact min over positions = mu when mu<1 ({n_attained} of {n_inst} instances), >=1 otherwise')

# Thm1(i) at random positions and arbitrary increasing probes (not CM9 layouts)
bad = 0
for trial in range(3000):
    pr = sorted(rand_frac(F(1, 10), V - F(1, 10)) for _ in range(4))
    if len(set(pr)) < 4:
        continue
    tau = rand_frac(F(1, 1000), F(2, 5))
    z0 = Sq(tau, 0, 2)
    p = rand_frac(z0.w / 2, V - z0.w / 2)
    zz = Sq(tau, p, 2)
    m = four_probe_mass(zz, pr)
    if m < 1:
        n_rand += 1
        cells = [(F(0), pr[0])] + [(pr[k], pr[k + 1]) for k in range(3)] + [(pr[3], V)]
        ks = [k for k, (lo, hi) in enumerate(cells) if lo < p < hi]
        if len(ks) != 1:
            bad += 1
            continue
        k = ks[0]
        lo, hi = cells[k]
        if 1 <= k <= 3:
            bound = phi(zz.w, hi - lo)
        elif k == 0:
            a = p - zz.w / 2
            bound = (2 * zz.w - 2 * pr[0] + 2 * a) / (zz.w ** 2 - 1)
            bad += not (bound >= phi(zz.w, pr[0]))
        else:
            a = V - p - zz.w / 2
            bound = (2 * zz.w - 2 * (V - pr[3]) + 2 * a) / (zz.w ** 2 - 1)
            bad += not (bound >= phi(zz.w, V - pr[3]))
        bad += not (m >= bound)
ok(bad == 0, f'Thm1(i) incl. wall refinement at {n_rand} random positions with M<1 (arbitrary probes)')

# ---- Task 1(b) ----
wcrit = 1 / (V - 3 - b)
ok(wcrit == F(5722500, 4588621) and F(12471065, 10 ** 7) < wcrit < F(12471070, 10 ** 7), 'w_crit = 5722500/4588621 in (1.2471065,1.2471070), rounds to 1.247107')
# bound 1/(V-2-b-1/w*) <= 1  iff  w* >= wcrit  (checked at both sides)
for ws in (wcrit - F(1, 10 ** 6), wcrit, wcrit + F(1, 10 ** 6)):
    ok((1 / (V - 2 - b - 1 / ws) <= 1) == (ws >= wcrit), f'vacuity iff w*>=w_crit at w*={ffmt(ws, 7)}')
# (2) 12/29 chord below h(d)
h = lambda d: (W - 2 * d) / T
for d in (b / 2, F(9, 20), D):
    c_ = chord_axis(Sq(F(12, 29), 2, 2), 0, 2 + d)
    ok(c_ < h(d), f'12/29 chord {ffmt(c_, 5)} < h(d) = {ffmt(h(d), 5)} at d = {ffmt(d, 5)}')
# (3) the explicit chain
L0 = V
tA = F(0)
sqs = [Sq(0, F(1, 2), 2), Sq(0, F(3, 2), 2), Sq(F(12, 29), 2 + F(985, 2786), 2),
       Sq(F(1, 60), 2 + F(985, 1393) + F(3601, 7438), 2), Sq(0, V - F(1, 2), 2)]
ok(sqs[3].w == F(3719, 3601), '1/60 width 3719/3601')
chain_ok = all(abs(sqs[i].C[0] - sqs[j].C[0]) >= (sqs[i].box + sqs[j].box) / 2 for i in range(5) for j in range(i + 1, 5))
xcont = all(s_.C[0] - s_.w / 2 >= 0 and s_.C[0] + s_.w / 2 <= V for s_ in sqs)
ok(chain_ok and xcont, 'explicit chain: disjoint open box x-projections, x-extents inside [0,V]')
u1, u2, u3 = (s_.C[0] for s_ in sqs[1:4])
ok(u1 > V - 1 - F(5, 2) * b and u1 - q > D, f'u1 = 3/2 violates CM9 pin; u1-q = {ffmt(u1 - q, 4)} > D = {ffmt(D, 5)}')
pr = cm9_probes(u1, u2, u3)
pc = [chord_axis(sqs[1], 0, pr[0]), chord_axis(sqs[1], 0, pr[1]), chord_axis(sqs[2], 0, pr[1]),
      chord_axis(sqs[2], 0, pr[2]), chord_axis(sqs[3], 0, pr[2]), chord_axis(sqs[3], 0, pr[3])]
pm = sum(pc, F(0))
ok(pc[0] == 0 and pc[1] == 1 and F(37858, 10 ** 4) < pm < F(37860, 10 ** 4) and pm < 4 * V - 14 < B,
   f'explicit chain pinned chords {[ffmt(x, 4) for x in pc]} sum {ffmt(pm, 5)} < 4V-14 = {ffmt(4 * V - 14, 4)}')
pair_ov = [(i, j) for i in range(5) for j in range(i + 1, 5) if sat_overlap(Sq(sqs[i].tau, sqs[i].C[0], 2), Sq(sqs[j].tau, sqs[j].C[0], 2))]
print(f'INFO explicit chain with all centres at the same height: overlapping pairs {pair_ov} (a box chain, not a packing)')
# (4) outer gap bound at pinned boxes 985/1393 (~1/sqrt2)
bb = F(985, 1393)
ok(V - 1 - bb - (bb + 3 * bb) / 4 - q > F(127, 100), f'outer-gap bound with boxes 985/1393 = {ffmt(V - 1 - 2 * bb - q, 4)} > 1.27')

# ---- Theorem A ----
P = lambda w_: (1 - sigma) * (w_ * w_ - 1) - 2 * (w_ - q)
wl, wh = F(1216867, 10 ** 6), F(1216868, 10 ** 6)
ok(P(wl) < 0 < P(wh) and 1 / (1 - sigma) < wl, 'w_A in [1.216867,1.216868], P increasing there')
ok(P(1) < 0, 'smaller root < 1 (P(1) < 0 and P -> +inf)')
ok(2 * (S2lo - Gout) > 1 - sigma, '2(sqrt2 - G_out) > 1 - sigma (interior-cell exclusion)')
ok((1 - sigma) / 2 - S2lo + q < F(4815, 10 ** 5), 'a_max = (1-sigma)/2 - sqrt2 + q < 0.04815')
ok((1 - sigma) / 2 - S2hi + q > F(48147, 10 ** 6), 'a_max > 0.048147 (bound essentially sharp as stated)')
x_lo, x_hi = 7 * PIlo / 90, 7 * PIhi / 90
cos_up = 1 - x_lo ** 2 / 2 + x_lo ** 4 / 24
sin_up = x_hi - x_hi ** 3 / 6 + x_hi ** 5 / 120
ok(cos_up + sin_up < wl, f'cos14+sin14 < {ffmt(cos_up + sin_up, 6)} < w_A')
# f(w) = (1-sigma)(w^2-1)/2 - w + q increasing on [w_A, sqrt2]: derivative (1-sigma) w - 1 > 0
ok((1 - sigma) * wl - 1 > 0, "f'(w) > 0 on [w_A, sqrt2]")

# ---- sanity test of the CM9 pinned-profile lemma (dependency; not an audit of CM9) ----
npp = badpp = 0
for _ in range(2000):
    tau = rand_frac(F(400, 10000), F(790, 10000))
    zz = Sq(tau, 2, 2)
    if not (w0 <= zz.w <= W):
        continue
    d = rand_frac(b / 2, D)
    npp += 1
    badpp += not (chord_axis(zz, 0, 2 + d) >= (W - 2 * d) / T)
ok(badpp == 0 and npp > 500, f'CM9 pinned profile chord >= (W-2d)/T at {npp} random (w in [w0,W], d in [b/2,D])')

# ---- Lemma AX sharpness: cross packing ----
L = 4 + F(985, 1393)
for sgn in (1, -1):
    sq = []
    for ox in (0, L - 2):
        for oy in (0, L - 2):
            for i in (0, 1):
                for j in (0, 1):
                    sq.append(Sq(0, ox + F(1, 2) + i, oy + F(1, 2) + j, sgn))
    sq.append(Sq(F(12, 29), L / 2, L / 2, sgn))
    cont = all(contained(s_, L) for s_ in sq)
    ov = [(i, j) for i in range(17) for j in range(i + 1, 17) if sat_overlap(sq[i], sq[j])]
    ok(cont and not ov and sum(s_.w > W for s_ in sq) == 1,
       f'cross packing at L = 4+985/1393 (sgn {sgn:+d}): contained, no overlapping pair, m = 1, L - V = {ffmt(L - V, 5)}')
ok(L - 4 == F(985, 1393) and F(985, 1393) ** 2 > F(1, 2) and F(985, 1393) - S2lo / 2 < F(4, 10 ** 7),
   'L-4 = 985/1393 exceeds 1/sqrt2 by < 4e-7 (consistent with Lemma AX; sharp)')
ok(V < 4 + S2lo / 2, 'V < 4 + 1/sqrt2')

print('ADV TASK1: ALL EXACT CHECKS PASS' if not FAILS else f'ADV TASK1: {len(FAILS)} FAILURES: {FAILS[:5]}')
