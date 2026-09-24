"""k_check.py -- NON-AUTHOR exact recomputation for consumer-design-v2 (Team A run 20260924-18).

Own code (imports only k_geom.py from this directory).  Fractions only; no floats in any decision.
Usage:  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 k_check.py   -> K CHECK PASS / FAIL
Parts
  K0  registry statuses at 7acccd2 (git show, read-only)
  K1  INNERWIT78: tilt boxes, typing rows, containment in [0,L0]^2, T-T SAT, H* avoidance (L0 and V), XR overlap sets
      and SAT penetration depths
  K2  V5: maximal XR reach beyond anchors
  K3  Stage 1 uniform on the consumer boxes (box-corollary bounds, wall bound, rank screen) -- box lower endpoints
  K4  Stage 1 per token at INNERWIT78 (tilt-0 Fix poses, Lemma E vs BOTH T); T0-T1 Lemma E
  K5  Stage 3 per token at INNERWIT78 (tilt-0 Fix poses in [0,L0]^2 whose interiors miss BOTH T; exact SAT)
  K6  Stage 2 numbers (wall-adaptive core sides, rho < 1/9 hypothesis)
  K7  S1J-78 at INNERWIT78: own pinned boxes and own branch-and-bound on token (0,3)
  K8  S1J-NBHD78: T centres in z_i +- 1/1000, tilts >= lower ends of I_7, I_8
  K9  S1J-WIT78 exact point (author data as input)
  K10 controls: E1 at V (Lemma E on 136 pairs, wall inequality); nine si20 16-square packings: exact admissibility and
      every S1J constraint at the actual token centres
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

import k_geom as g

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ok = True


def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg, flush=True)
    ok = ok and bool(c)


def fl(x):
    return '%.7f' % float(x)


# ------------------------------------------------------------------ K0
reg = json.loads(subprocess.run([GIT, '-C', ROOT, 'show', '7acccd2:control/claims.json'], capture_output=True,
                                check=True).stdout)
st = {c['id']: c['status'] for c in reg['claims']}
want = {'C14-FOUND': 'accepted-master-audited', 'ATC': 'accepted-master-audited',
        'SHARED-ANGLE': 'accepted-master-audited', 'ATC-CROSS': 'accepted-master-audited',
        'ATCBOX77': 'accepted-master-audited', 'S2': 'accepted-master-audited',
        'EXT461': 'accepted-master-audited',
        'ORIENTATION-PATH': 'master-proof-audit-pending', 'WALL-ADAPTIVE-CORE': 'master-proof-audit-pending',
        'FREE-SQUARE-Q4': 'master-proof-audit-pending', 'ROTATION-ARC': 'master-proof-audit-pending',
        'COREBAR-CEILING': 'master-proof-audit-pending'}
chk(all(st.get(k) == v for k, v in want.items()), 'K0 registry statuses at 7acccd2 match the author citations: %s'
    % {k: st.get(k) for k in want})
chk(not any(i.startswith('TEAM-A-R16') or i.startswith('TEAM-A-R18') or 'XR' in i for i in st),
    'K0 XR, TE, INNERWIT78, S1J78 are NOT registered at 7acccd2 (candidates only)')

# ------------------------------------------------------------------ K1 INNERWIT78
WM = [F(388093, 1000000), F(502689, 1280000)]
WZ = [(F(2143266, 10 ** 6), F(3105171, 10 ** 6)), (F(1408515, 10 ** 6), F(2392746, 10 ** 6))]
BOX = [7, 8]
fr = [g.frame(WM[i], -1) for i in range(2)]
TP = [g.square(WZ[i][0], WZ[i][1], fr[i][0], fr[i][1]) for i in range(2)]
wT = [g.width(WM[i]) for i in range(2)]
for i in range(2):
    lo, hi = g.Ibox(BOX[i])
    chk(lo <= WM[i] <= hi, 'K1 m%d in I_%d' % (i, BOX[i]))
    c, a = g.frame(WM[i])
    chk(c > a > 0, 'K1 T%d unsigned tilt in (0, pi/4)' % i)
    f = g.ftype(WM[i])
    x, y = WZ[i]
    sl = min(x - f / 2 - g.s, g.EX - x - f / 2, y - f / 2 - 2 * g.s, g.EY - y - f / 2)
    chk(sl >= 0, 'K1 T%d cell-0102 typing rows, own f, min slack %s' % (i, fl(sl)))
    zb = g.zbox(BOX[i])
    chk(zb[0][0] <= x <= zb[0][1] and zb[1][0] <= y <= zb[1][1], 'K1 z%d in Z(I_%d) (Lemma TY box)' % (i, BOX[i]))
    chk(g.inside(TP[i], g.L0), 'K1 T%d inside [0,L0]^2, L0 = 4675/1000' % i)
gTT = g.gap(TP[0], TP[1])
chk(gTT > 0, 'K1 T0,T1 interiors disjoint, SAT gap %s' % fl(gTT))
for L in (g.L0, g.V):
    for i in range(2):
        gm = min(g.gap(TP[i], g.rect(g.fixr(t[0], L)[1] - g.HALF, g.fixr(t[0], L)[0] + g.HALF,
                                     g.fixr(t[1], L)[1] - g.HALF, g.fixr(t[1], L)[0] + g.HALF)) for t in g.TOKS)
        chk(gm >= 0, 'K1 T%d misses int(H*) of all 14 tokens at L=%s (min gap %s)' % (i, L, fl(gm)))
XR = g.xr_rects()
chk(len(XR) == 28, 'K1 28 XR rectangles for si12')
for i in range(2):
    hits = sorted((t, ax, -g.gap(TP[i], g.rect(rx[0], rx[1], ry[0], ry[1])))
                  for (t, ax, rx, ry, _) in XR if g.gap(TP[i], g.rect(rx[0], rx[1], ry[0], ry[1])) < 0)
    print('INFO K1 T%d XR overlaps (token, axis, SAT depth): %s' % (i, [(h[0], h[1], fl(h[2])) for h in hits]))
    exp = [((2, 2), 'h'), ((2, 2), 'v')] if i == 0 else [((1, 1), 'h'), ((1, 1), 'v')]
    chk([(h[0], h[1]) for h in hits] == exp, 'K1 T%d overlaps exactly the XR rectangles %s' % (i, exp))

# ------------------------------------------------------------------ K2 V5
reach = F(0)
for (t, ax, rx, ry, (ga, ha)) in XR:
    lo, hi = (ry if ax == 'v' else rx)
    reach = max(reach, ga - lo, hi - ha)
chk(reach == 4 - 4 * g.s == F(63, 1000), 'K2 (V5) maximal XR reach beyond anchors = %s = 4 - 4s' % reach)
r23 = [r for r in XR if r[0] == (2, 3) and r[1] == 'v'][0]
chk(r23[3] == (g.V - 1, F(4)), 'K2 example (2,3)v has y-range [V-1, 4]')

# ------------------------------------------------------------------ K3 Stage 1 uniform on the consumer boxes
R2CAP = F(145711, 100000)          # >= ((1+sqrt2)/2)^2 = (3+2 sqrt2)/4, since sqrt2 < 1.41422
chk((3 + 2 * F(141422, 100000)) / 4 <= R2CAP and F(141422, 100000) ** 2 > 2, 'K3 rational cap for ((1+sqrt2)/2)^2')
Z = {j: g.zbox(j) for j in (7, 8)}
vac = all(g.maxd2(Z[j], g.fixbox(t, g.V)) >= R2CAP for j in (7, 8) for t in g.TOKS) and \
    g.maxd2(Z[7], Z[8]) >= R2CAP
mn = min(min(g.maxd2(Z[j], g.fixbox(t, g.V)) for j in (7, 8) for t in g.TOKS), g.maxd2(Z[7], Z[8]))
chk(vac, 'K3 every T-token and T0-T1 sup distance over the consumer boxes >= (1+sqrt2)/2 (min sup^2 %s): '
         'every b_ij = B(2R-1) = pi/4' % fl(mn))
for j in (7, 8):
    (x0, x1), (y0, y1) = Z[j]
    p = ((x0 + x1) / 2, (y0 + y1) / 2)
    h = min(p[0], p[1], g.L0 - p[0], g.L0 - p[1])
    chk(2 * h * h >= 1, 'K3 Z(I_%d) contains a point at wall distance %s >= sqrt2/2 (L0): wall edge = pi/4' % (j, fl(h)))
w7, w8 = g.width(g.Ibox(7)[0]), g.width(g.Ibox(8)[0])
rhs = 2 + 1 / w7 + 1 / w8 + 1
chk(rhs < F(461300, 99853), 'K3 rank screen (k=5, N=17): right side <= 2 + 1/w(I7 lo) + 1/w(I8 lo) + 1 = %s < '
                            '461300/99853 for every tilt in the box and any T2 width' % fl(rhs))

# ------------------------------------------------------------------ K4 Stage 1 per token
RE2 = [((1 + wT[i]) / 2) ** 2 for i in range(2)]      # tilt-0 token: delta = t_i exactly


def d2(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def grid(t, L, n):
    (x0, x1), (y0, y1) = g.fixbox(t, L)
    return [(x0 + (x1 - x0) * F(i, n), y0 + (y1 - y0) * F(j, n)) for i in range(n + 1) for j in range(n + 1)]


worst = None
for t in g.TOKS:
    best = max(grid(t, g.L0, 10), key=lambda p: min(d2(p, WZ[i]) - RE2[i] for i in range(2)))
    sl = min(d2(best, WZ[i]) - RE2[i] for i in range(2))
    worst = sl if worst is None else min(worst, sl)
    if sl < 0:
        print('INFO K4 token %s has no passing grid pose' % (t,))
chk(worst >= 0, 'K4 every token has a tilt-0 L0-Fix centre satisfying Lemma E against BOTH T (worst best-slack %s)'
    % fl(worst))
c, sn = (fr[0][0] * fr[1][0] + fr[0][1] * fr[1][1], fr[0][1] * fr[1][0] - fr[0][0] * fr[1][1])
wr = abs(c) + abs(sn)
chk(d2(WZ[0], WZ[1]) >= ((1 + wr) / 2) ** 2, 'K4 T0-T1 Lemma E: %s >= %s (squared)' %
    (fl(d2(WZ[0], WZ[1])), fl(((1 + wr) / 2) ** 2)))

# ------------------------------------------------------------------ K5 Stage 3 per token
worst = None
chosen = {}
for t in g.TOKS:
    cand = []
    for p in grid(t, g.L0, 12):
        P = g.square(p[0], p[1], F(1), F(0))
        if g.inside(P, g.L0):
            cand.append((min(g.gap(P, TP[0]), g.gap(P, TP[1])), p))
    gbest, p = max(cand)
    chosen[t] = p
    worst = gbest if worst is None else min(worst, gbest)
chk(worst > 0, 'K5 every token has a tilt-0 L0-Fix pose inside [0,L0]^2 whose interior misses BOTH T (worst best gap %s)'
    % fl(worst))
over = [(a, b) for a in g.TOKS for b in g.TOKS if a < b and
        g.gap(g.square(chosen[a][0], chosen[a][1], F(1), F(0)), g.square(chosen[b][0], chosen[b][1], F(1), F(0))) < 0]
print('INFO K5 my per-token completions overlap each other in %d pairs (per-token only; not a joint completion)' % len(over))

# ------------------------------------------------------------------ K6 Stage 2 numbers
for i in range(2):
    for L in (g.L0, g.V):
        h = min(WZ[i][0], WZ[i][1], L - WZ[i][0], L - WZ[i][1])
        chk(1 / (2 * h) < 1 / wT[i], 'K6 T%d L=%s: wall-core side 1/(2h) = %s < 1/w(t) = %s' %
            (i, L, fl(1 / (2 * h)), fl(1 / wT[i])))
for j in (7, 8):
    (x0, x1), (y0, y1) = g.zbox(j)
    Lm = F(461300, 99853)                           # EXT461 (accepted): every packing has L > Lm
    hmin = min(x0, y0, Lm - x1, Lm - y1)             # smallest nearest-wall distance over Z(I_j), any L in (Lm, V]
    wup = g.width(g.Ibox(j)[1])                     # largest width on I_j (w increasing below sqrt2-1)
    chk(1 / (2 * hmin) < 1 / wup, 'K6 uniform over Z(I_%d), every L in (461300/99853, V]: wall-core side <= %s < 1/w_max = %s'
        % (j, fl(1 / (2 * hmin)), fl(1 / wup)))
Hmin = min(g.fixr(0, g.V)[1], g.V - g.fixr(3, g.V)[0])
chk(1 / (2 * Hmin) < g.s, 'K6 wall tokens: sup wall distance over a Fix box >= %s, so 1/(2H) <= %s < s' %
    (fl(Hmin), fl(1 / (2 * Hmin))))
hw = min((g.fixr(k, g.V)[1] - g.fixr(k, g.V)[0]) / 2 for k in range(4))
chk(hw > F(1, 9), 'K6 every Fix centre range has half-width >= %s > 1/9: ADAPTIVE_CORE (rho<1/9) needs a cover' % fl(hw))
rho_frame = F(1, 64) - F(1, 64) ** 3 / 6       # sin(1/64) >= this: a token frame box needs rho >= sin(1/64)
print('INFO K6 a single frame box for |tau|<=1/64 around tau=0 needs rho >= sin(1/64) > %s, kappa <= %s' %
      (fl(rho_frame), fl(1 - 9 * rho_frame)))


# ------------------------------------------------------------------ K7 / K8 S1J-78
def pinned_cover(tbox, zb, R2, depth):
    """Adaptive dyadic cover of {p in tbox : sup_{z in zb} |p - z| >= R}; cells with sup distance < R are removed."""
    cells = [tbox]
    for _ in range(depth):
        nxt = []
        for c in cells:
            for q in g.quarter(c):
                if g.maxd2(q, zb) >= R2:
                    nxt.append(q)
        cells = nxt
    return [c for c in cells if g.maxd2(c, zb) >= R2]


def s1j3(z1b, R12, z0b, R02, depth_pin=10, depth_b=14):
    """Tokens A=(0,2) vs T1, C=(1,3) vs T0, B=(0,3) between them.  Returns (refuted?, info)."""
    A, B, C = (0, 2), (0, 3), (1, 3)
    covA = pinned_cover(g.fixbox(A, g.V), z1b, R12, depth_pin)
    covC = pinned_cover(g.fixbox(C, g.V), z0b, R02, depth_pin)
    if not covA or not covC:
        return True, ('pin empty', len(covA), len(covC), None, None)
    bA, bC = g.bbox(covA), g.bbox(covC)
    stack = [(g.fixbox(B, g.V), 0)]
    leaves = 0
    while stack:
        c, dp = stack.pop()
        if g.maxd2(c, bA) < 1 or g.maxd2(c, bC) < 1:
            leaves += 1
            continue
        if dp >= depth_b:
            return False, ('B cell survives', c, bA, bC, leaves)
        stack.extend((q, dp + 1) for q in g.quarter(c))
    return True, ('B empty', leaves, bA, bC, None)


R2T = [g.R2_tok(WM[0]), g.R2_tok(WM[1])]
print('INFO K7 R0 >= %s, R1 >= %s' % (fl(g.sqrt_down(R2T[0])), fl(g.sqrt_down(R2T[1]))))
# own pinned boxes, by the closed-form monotone bounds (independent of the cover code)
bxA, byA = g.fixbox((0, 2), g.V)
bxC, byC = g.fixbox((1, 3), g.V)
chk(bxA[1] < WZ[1][0] and byA[0] > WZ[1][1], 'K7 (0,2) box lies strictly up-left of z1 (monotone distance)')
yA = WZ[1][1] + g.sqrt_down(R2T[1] - (WZ[1][0] - bxA[0]) ** 2)
xA = WZ[1][0] - g.sqrt_down(R2T[1] - (byA[1] - WZ[1][1]) ** 2)
print('INFO K7 (0,2) pinned into [1/2, %s] x [%s, %s]' % (fl(xA), fl(yA), fl(byA[1])))
chk(byC[0] > WZ[0][1] and (bxC[1] - WZ[0][0]) ** 2 + (byC[1] - WZ[0][1]) ** 2 < R2T[0],
    'K7 no point of the (1,3) box at or right of z0x is far enough from z0')
xC = WZ[0][0] - g.sqrt_down(R2T[0] - (byC[1] - WZ[0][1]) ** 2)
yC = WZ[0][1] + g.sqrt_down(R2T[0] - (WZ[0][0] - bxC[0]) ** 2)
print('INFO K7 (1,3) pinned into [%s, %s] x [%s, %s]' % (fl(bxC[0]), fl(xC), fl(yC), fl(byC[1])))
ref, info = s1j3(g.pt(WZ[1]), R2T[1], g.pt(WZ[0]), R2T[0])
print('INFO K7 cover bboxes: (0,2) %s, (1,3) %s' % ([[fl(v) for v in iv] for iv in info[2]],
                                                   [[fl(v) for v in iv] for iv in info[3]]))
chk(ref, 'K7 S1J-78 at INNERWIT78: token (0,3) has no position (own branch-and-bound, %s leaves)' % info[1])
# second route: the closed-form pinned boxes (proof-style, no covers) also leave (0,3) no position
def b_refute(bA, bC, depth_b=14):
    stack = [(g.fixbox((0, 3), g.V), 0)]
    n = 0
    while stack:
        c, dp = stack.pop()
        if g.maxd2(c, bA) < 1 or g.maxd2(c, bC) < 1:
            n += 1
            continue
        if dp >= depth_b:
            return False, n
        stack.extend((q, dp + 1) for q in g.quarter(c))
    return True, n


r2, n2 = b_refute(((g.HALF, xA), (yA, byA[1])), ((bxC[0], xC), (yC, byC[1])))
chk(r2, 'K7 route 2: with the closed-form pinned boxes (0,3) has no position (%d leaves)' % n2)
# mutations of the 3-token certificate
for nm, (a1, a2) in {'noT0': ((g.pt(WZ[1]), R2T[1]), (g.pt(WZ[0]), F(0))),
                     'noT1': ((g.pt(WZ[1]), F(0)), (g.pt(WZ[0]), R2T[0]))}.items():
    r, inf = s1j3(a1[0], a1[1], a2[0], a2[1], 8, 10)
    chk(not r, 'K7 mutation %s: the 3-token certificate no longer refutes (a (0,3) cell survives)' % nm)
# K8: uniform neighbourhood
dl = F(1, 1000)
zb = [((WZ[i][0] - dl, WZ[i][0] + dl), (WZ[i][1] - dl, WZ[i][1] + dl)) for i in range(2)]
R2lo = [g.R2_tok(g.Ibox(7)[0]), g.R2_tok(g.Ibox(8)[0])]
ref, info = s1j3(zb[1], R2lo[1], zb[0], R2lo[0])
chk(ref, 'K8 S1J-NBHD78: centres z_i +- 1/1000, unsigned tilts >= lower ends of I_7 / I_8: (0,3) has no position (%s leaves)'
    % info[1])
for den in (700, 500, 400, 300):
    dl = F(1, den)
    zbb = [((WZ[i][0] - dl, WZ[i][0] + dl), (WZ[i][1] - dl, WZ[i][1] + dl)) for i in range(2)]
    r, _ = s1j3(zbb[1], R2lo[1], zbb[0], R2lo[0], 10, 12)
    print('INFO K8 3-token certificate at delta = 1/%d: %s' % (den, 'REFUTED' if r else 'not refuted by these 3 tokens'))

# ------------------------------------------------------------------ K9 S1J-WIT78
WM9 = [g.Ibox(7)[0], g.Ibox(8)[0]]
WZ9 = [(F(2324500, 10 ** 6), F(2344500, 10 ** 6)), (F(1576533, 10 ** 6), F(3028953, 10 ** 6))]
RAW = {(0, 0): ('0.5512', '1.0237'), (0, 2): ('0.5000', '2.4606'), (0, 3): ('0.5000', '3.9161'),
       (1, 0): ('1.7823', '0.5000'), (1, 1): ('1.4764', '1.4764'), (1, 3): ('1.9852', '4.1756'),
       (2, 0): ('2.8106', '0.5218'), (2, 1): ('3.1992', '1.4764'), (2, 2): ('3.1992', '3.1856'),
       (2, 3): ('2.9991', '4.1756'), (3, 0): ('3.8320', '0.6492'), (3, 1): ('4.1756', '1.8013'),
       (3, 2): ('4.1664', '2.8311'), (3, 3): ('4.0140', '4.1756')}
P9 = {}
for t, (x, y) in RAW.items():
    (x0, x1), (y0, y1) = g.fixbox(t, g.L0)
    P9[t] = (min(max(F(x), x0), x1), min(max(F(y), y0), y1))
chk(sorted(P9) == sorted(g.TOKS), 'K9 fourteen si12 tokens')
fr9 = [g.frame(WM9[i], -1) for i in range(2)]
TP9 = [g.square(WZ9[i][0], WZ9[i][1], fr9[i][0], fr9[i][1]) for i in range(2)]
for i in range(2):
    f = g.ftype(WM9[i])
    x, y = WZ9[i]
    sl = min(x - f / 2 - g.s, g.EX - x - f / 2, y - f / 2 - 2 * g.s, g.EY - y - f / 2)
    chk(sl >= 0 and g.inside(TP9[i], g.L0), 'K9 T%d typing (slack %s) and inside [0,L0]^2' % (i, fl(sl)))
chk(g.gap(TP9[0], TP9[1]) >= 0, 'K9 T0,T1 interiors disjoint (gap %s)' % fl(g.gap(TP9[0], TP9[1])))
mt = min(d2(P9[a], P9[b]) for a in P9 for b in P9 if a < b)
w9 = [g.width(WM9[i]) for i in range(2)]
ms = min(d2(P9[t], WZ9[i]) - ((1 + w9[i]) / 2) ** 2 for t in P9 for i in range(2))
chk(mt >= 1 and ms >= 0, 'K9 token-token d^2 >= 1 (min %s) and T-token d^2 - ((1+w(t))/2)^2 >= 0 (min %s)'
    % (fl(mt), fl(ms)))
# the S1J model's R is weaker than (1+w(t))/2:
chk(all(g.R2_tok(WM9[i]) <= ((1 + w9[i]) / 2) ** 2 for i in range(2)), 'K9 hence every S1J (DT) row holds')
xr9 = [[(t, ax) for (t, ax, rx, ry, _) in XR if g.gap(TP9[i], g.rect(rx[0], rx[1], ry[0], ry[1])) < 0] for i in range(2)]
print('INFO K9 XR overlaps of the S1J-WIT78 pair: T0 %s, T1 %s' % (xr9[0], xr9[1]))
chk(bool(xr9[0] or xr9[1]), 'K9 the pair violates XR')
# full-square sanity (information): are the tilt-0 tokens even disjoint from the T squares?
fs = sum(1 for t in P9 for i in range(2) if g.gap(g.square(P9[t][0], P9[t][1], F(1), F(0)), TP9[i]) < 0)
tt = sum(1 for a in P9 for b in P9 if a < b and
         g.gap(g.square(P9[a][0], P9[a][1], F(1), F(0)), g.square(P9[b][0], P9[b][1], F(1), F(0))) < 0)
print('INFO K9 full-square overlaps in S1J-WIT78: T-token %d, token-token %d (S1J is a distance relaxation)' % (fs, tt))

# ------------------------------------------------------------------ K10 controls
E1 = json.load(open(os.path.join(HERE, 'out', 'e1_rational_at_V.json')))
sq = [((F(q['x']), F(q['y'])), (F(q['cos']), F(q['sin']))) for q in E1['squares']]
chk(F(E1['L']) == g.V and len(sq) == 17 and all(c * c + sn * sn == 1 for (_, (c, sn)) in sq), 'K10 E1V: 17 exact unit frames at L=V')
EP = [g.square(z[0], z[1], f[0], f[1]) for (z, f) in sq]
chk(all(g.inside(P, g.V) for P in EP) and all(g.gap(EP[i], EP[j]) >= 0 for i in range(17) for j in range(i + 1, 17)),
    'K10 E1V admissible (containment, 136 exact SAT pairs)')
bad = 0
for i in range(17):
    for j in range(i + 1, 17):
        (c1, s1), (c2, s2) = sq[i][1], sq[j][1]
        w = abs(c1 * c2 + s1 * s2) + abs(s1 * c2 - c1 * s2)
        bad += d2(sq[i][0], sq[j][0]) < ((1 + w) / 2) ** 2
chk(bad == 0, 'K10 E1V passes Lemma E on all 136 pairs')
chk(all(abs(f[0]) + abs(f[1]) <= 2 * min(z[0], z[1], g.V - z[0], g.V - z[1]) for (z, f) in sq), 'K10 E1V wall inequality')
ntilt = sum(1 for (_, (c, sn)) in sq if abs(sn) <= F(1, 64) * abs(c) or abs(c) <= F(1, 64) * abs(sn))
print('INFO K10 E1V has %d squares with |tan(tilt)| <= 1/64 (C14 needs 14): outside si12' % ntilt)

files = sorted([os.path.join(ROOT, 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction', f)
                for f in os.listdir(os.path.join(ROOT, 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction'))
                if f.startswith('exact_')]) + \
    sorted([os.path.join(ROOT, 'teams/team-a/runs/20260924-01/adversary-rks1/pack16', f)
            for f in os.listdir(os.path.join(ROOT, 'teams/team-a/runs/20260924-01/adversary-rks1/pack16'))])
chk(len(files) == 9, 'K10 nine si20 16-square data files')
allok = True
for fpath in files:
    w = json.load(open(fpath))
    Ts = [(F(w['m'][i]), int(w['signs'][i]), (F(w['T'][i][0]), F(w['T'][i][1]))) for i in range(2)]
    if 'A' in w:
        toks = {(int(k[0]), int(k[1])): (F(v[0]), F(v[1]), F(v[2])) for k, v in w['A'].items()}
    else:
        toks = {(int(k[0]), int(k[1])): (F(v[0]), F(v[1]), F(0)) for k, v in w['cores'].items()}
    holes = frozenset((k, l) for k in range(4) for l in range(4) if (k, l) not in toks)
    polys = []
    for (m, sg, z) in Ts:
        c, a = g.frame(abs(m), 1 if m * sg >= 0 else -1)
        polys.append(g.square(z[0], z[1], c, a))
    for t, (x, y, m) in toks.items():
        c, a = g.frame(m, 1)
        polys.append(g.square(x, y, c, a))
    adm = all(g.inside(P, g.V) for P in polys) and all(g.gap(polys[i], polys[j]) >= 0
                                                        for i in range(16) for j in range(i + 1, 16))
    small = all(abs(m) <= F(1, 127) for (_, _, m) in toks.values())
    fixok = all(g.fixbox(t, g.V)[0][0] <= x <= g.fixbox(t, g.V)[0][1] and g.fixbox(t, g.V)[1][0] <= y <= g.fixbox(t, g.V)[1][1]
                for t, (x, y, _) in toks.items())
    s1j = True
    for (m, sg, z) in Ts:
        mm = abs(m)
        c, a = g.frame(mm)
        if mm <= F(1, 127) or not (c > a):
            continue
        s1j = s1j and all(d2((x, y), z) >= g.R2_tok(mm) for (x, y, _) in toks.values())
    s1j = s1j and all(d2(toks[a][:2], toks[b][:2]) >= 1 for a in toks for b in toks if a < b)
    allok = allok and adm and small and fixok and s1j and len(holes) == 2
    print('INFO K10 %s holes=%s admissible=%s |m_tok|<=1/127=%s Fix=%s S1J rows hold=%s' %
          (os.path.basename(fpath), sorted(holes), adm, small, fixok, s1j))
chk(allok, 'K10 all nine si20 packings are exact admissible 16-square packings with Fix tokens and satisfy every S1J row '
           '(so no sound S1J propagation can refute them)')

print('K CHECK PASS' if ok else 'K CHECK FAIL')
