#!/usr/bin/env python3
"""notch-audit: non-author exact checks for NOTCH / CENTRE-STARS / CENTRE-STAR-CEILING.

Team A run 20260924-20, queue item A-20260924-017 rev 1.  Auditor's own code.
It does NOT import or execute the master's check.py, centre_stars.py or any
other producer module.  Master inputs are read read-only with
`git show ea72fa9:<path>` and their sha256 are compared with MANIFEST.json.

Arithmetic: fractions.Fraction and integers only.  No floats anywhere in this
file.  Never run with python -O (assertions are the certificate).

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-audit/audit_notch.py
Writes teams/team-a/runs/20260924-20/notch-audit/audit_notch_output.json
"""
import hashlib
import json
import random
import subprocess
import sys
from fractions import Fraction as F
from itertools import combinations, product
from math import isqrt
from pathlib import Path

assert __debug__, 'never run this certificate with python -O'

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PIN = 'ea72fa9'
MDIR = 'research/master/centre-stars-20260924'
HALF = F(1, 2)
QUARTER = F(1, 4)
OUT = {'pin': PIN, 'scope': 'non-author exact audit checks; Fraction only'}


def gshow(path):
    r = subprocess.run([GIT, '-C', str(ROOT), 'show', f'{PIN}:{path}'],
                       capture_output=True, check=True)
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- provenance
manifest = json.loads(gshow(f'{MDIR}/MANIFEST.json'))
prov = {}
for rec in manifest['files']:
    got = sha(gshow(rec['path']))
    assert got == rec['sha256'], rec['path']
    prov[rec['path'].split('/')[-1]] = got
OUT['provenance_manifest_hashes_match'] = len(prov)

# ---------------------------------------------------------------- geometry


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def J(u):
    return (-u[1], u[0])


def square_vertices(p, u, sx=F(1), sy=F(1)):
    """Closed rectangle centred at p, side sx along u and sy along Ju."""
    v = J(u)
    return [(p[0] + e * sx / 2 * u[0] + f * sy / 2 * v[0],
             p[1] + e * sx / 2 * u[1] + f * sy / 2 * v[1])
            for e, f in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def box_vertices(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sat_margin(P, Q, normals):
    """max over the given normals of the separation gap; for two convex
    polygons whose edge normals are all listed, interiors are disjoint iff
    the result is >= 0 (weak separating line; contact allowed)."""
    best = None
    for n in normals:
        pv = [dot(n, v) for v in P]
        qv = [dot(n, v) for v in Q]
        m = max(min(qv) - max(pv), min(pv) - max(qv))
        best = m if best is None else max(best, m)
    return best


AXES = [(F(1), F(0)), (F(0), F(1))]


def point_square_d2(q, p, u):
    """squared distance from point q to the closed unit square (p,u)."""
    d = (q[0] - p[0], q[1] - p[1])
    X, Y = dot(u, d), dot(J(u), d)
    return max(abs(X) - HALF, F(0)) ** 2 + max(abs(Y) - HALF, F(0)) ** 2


def frame_from_t(t):
    """rational point of the unit circle, angle 2*atan(t); t in [0,1] gives
    the closed first quadrant c,s>=0."""
    t = F(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def seg_min(a, b, d):
    """nearest point to 0 on segment [v,w], v=(a,d), w=(d,b); returns
    (t, z, |z|^2) with z = t v + (1-t) w."""
    v, w = (a, d), (d, b)
    z = (v[0] - w[0], v[1] - w[1])
    den = dot(z, z)
    t = F(0) if den == 0 else min(F(1), max(F(0), -dot(w, z) / den))
    p = (w[0] + t * z[0], w[1] + t * z[1])
    return t, p, dot(p, p)


def cond2(a, b, d, c, s):
    return a * c + d * s >= HALF and d * c + b * s >= HALF


def sqrt_lo(q, bits=80):
    """rational lower bound of sqrt(q), q>=0 rational (integer isqrt)."""
    scale = 1 << bits
    return F(isqrt(q.numerator * q.denominator * scale * scale), q.denominator * scale)


# ---------------------------------------------------------------- Theorem 1
# Test A: 'square avoids both finite rectangles' <=> (2), exact SAT.
# Rectangle sizes include the author's minimum-size regime (17/24 > 1/sqrt2,
# since 2*17^2 = 578 > 576) AND tiny sizes 1/100 (auditor's strengthening S1).
A_VALUES = [F(0), F(1, 20), F(7, 30), F(3, 10), F(2, 5), F(1, 2), F(3, 5), F(3, 4), F(9, 10)]
D_VALUES = [F(1, 50), F(1, 5), F(7, 20), F(2, 5), F(9, 20), F(49, 100)]
SIZES = [(F(17, 24), F(17, 24)), (F(1), F(1)), (F(5), F(5)),
         (F(1, 100), F(1, 100)), (F(1, 100), F(1)), (F(1), F(1, 100))]
FRAMES = sorted(set([frame_from_t(F(k, 48)) for k in range(49)] +
                    [(F(3, 5), F(4, 5)), (F(4, 5), F(3, 5)), (F(15, 17), F(8, 17)),
                     (F(8, 17), F(15, 17)), (F(12, 13), F(5, 13)), (F(5, 13), F(12, 13))]))
assert all(c * c + s * s == 1 and c >= 0 and s >= 0 for c, s in FRAMES)
assert 2 * 17 ** 2 > 24 ** 2


def avoid_both(a, b, d, c, s, wp, hp, wm, hm):
    sq = square_vertices((d, F(0)), (c, s))
    Rp = box_vertices(-wp, F(0), a, a + hp)
    Rm = box_vertices(-wm, F(0), -b - hm, -b)
    nrm = AXES + [(c, s), J((c, s))]
    return sat_margin(sq, Rp, nrm) >= 0 and sat_margin(sq, Rm, nrm) >= 0


def theorem1_instance(a, b, d, sizes, frames, stats):
    t, z, M2 = seg_min(a, b, d)
    feas_any = False
    for (c, s) in frames:
        c2 = cond2(a, b, d, c, s)
        for (w, h) in sizes:
            av = avoid_both(a, b, d, c, s, w, h, w, h)
            stats['sat_checks'] += 1
            if av != c2:
                stats['mismatch'].append([str(a), str(b), str(d), str(c), str(s), str(w), str(h), av, c2])
        T = (c + s) / 2 - d
        if T >= min(c, s):
            stats['nontriangular'] += 1
            assert not c2  # a non-triangular intrusion is never feasible
        if c2:
            feas_any = True
            # (2) implies the strictly triangular cap T < cs <= min(c,s)
            assert c > 0 and s > 0 and T < c * s <= min(c, s)
            # necessity of M>=1/2: any frame satisfying (2) forces |z|^2>=1/4
            assert M2 >= QUARTER
    # dual certificate / sufficiency: if M^2>=1/4 then u=z/|z| satisfies (2)
    if M2 >= QUARTER:
        v, w = (a, d), (d, b)
        assert z[0] >= 0 and z[1] >= 0 and z != (0, 0)
        assert dot(v, z) >= dot(z, z) and dot(w, z) >= dot(z, z)
        stats['dual_feasible'] += 1
    else:
        stats['dual_infeasible'] += 1
        assert not feas_any
    return M2


stats = {'sat_checks': 0, 'mismatch': [], 'nontriangular': 0,
         'dual_feasible': 0, 'dual_infeasible': 0, 'instances': 0}
for a, b, d in product(A_VALUES, A_VALUES, D_VALUES):
    if a + b < 1:
        stats['instances'] += 1
        theorem1_instance(a, b, d, SIZES, FRAMES, stats)

# random rational instances (deterministic seed), fewer sizes
rng = random.Random(20260924)
RAND_FRAMES = [frame_from_t(F(rng.randint(0, 1000), 1000)) for _ in range(40)]
for _ in range(400):
    ai = rng.randint(0, 999)
    a = F(ai, 1000)
    b = F(rng.randint(0, 999 - ai), 1000)
    assert a + b < 1
    d = F(rng.randint(1, 499), 1000)
    stats['instances'] += 1
    theorem1_instance(a, b, d, [(F(17, 24), F(17, 24)), (F(1, 100), F(1, 100))],
                      RAND_FRAMES + FRAMES[::6], stats)
# asymmetric rectangle sizes (different widths/heights above and below)
ASYM = [(F(1, 100), F(1), F(5), F(1, 100)), (F(17, 24), F(1, 100), F(1, 100), F(5)),
        (F(3), F(1, 1000), F(1, 1000), F(3))]
for a, b, d in product(A_VALUES[::2], A_VALUES[::2], D_VALUES):
    if a + b >= 1:
        continue
    for (c, s) in FRAMES[::2]:
        c2 = cond2(a, b, d, c, s)
        for (wp, hp, wm, hm) in ASYM:
            stats['sat_checks'] += 1
            if avoid_both(a, b, d, c, s, wp, hp, wm, hm) != c2:
                stats['mismatch'].append([str(a), str(b), str(d), str(c), str(s), 'asym'])
assert not stats['mismatch'], stats['mismatch'][:5]
OUT['theorem1_equivalence_tests'] = {k: (v if k != 'mismatch' else len(v)) for k, v in stats.items()}

# Test B: exact positive controls of sufficiency with an explicit rational
# frame near z/|z| whenever M^2 > 1/4 strictly (grid instances).
pos = 0
for a, b, d in product(A_VALUES, A_VALUES, D_VALUES):
    if a + b >= 1:
        continue
    t, z, M2 = seg_min(a, b, d)
    if M2 <= QUARTER:
        continue
    r = sqrt_lo(dot(z, z))
    tt = z[1] / (r + z[0])          # tan(theta/2) for direction ~ z/|z|
    tt = F(round(tt * 10 ** 6), 10 ** 6)
    c, s = frame_from_t(tt)
    if not cond2(a, b, d, c, s):
        continue                    # margin too thin for this rounding; not needed
    assert avoid_both(a, b, d, c, s, F(17, 24), F(17, 24), F(17, 24), F(17, 24))
    assert avoid_both(a, b, d, c, s, F(1, 100), F(1, 100), F(1, 100), F(1, 100))
    pos += 1
OUT['theorem1_sufficiency_explicit_rational_frames'] = pos

# Test C: formula (3) and t_* in the interior case; endpoint cases.
cnt_int = cnt_end = 0
for a, b, d in product(A_VALUES, A_VALUES, D_VALUES):
    if a + b >= 1:
        continue
    t, z, M2 = seg_min(a, b, d)
    den = (a - d) ** 2 + (d - b) ** 2
    if 0 < t < 1:
        assert M2 == (d * d - a * b) ** 2 / den
        cnt_int += 1
    else:
        cnt_end += 1
        assert M2 == (d * d + b * b if t == 0 else a * a + d * d)
        # the line distance never exceeds the segment distance
        if den:
            assert (d * d - a * b) ** 2 / den <= M2
OUT['formula3_interior_cases'] = cnt_int
OUT['formula3_endpoint_cases'] = cnt_end

# Test D: sharp legal double contact (7/30, 23/80, 9/20), frame (3/5,4/5).
a, b, d = F(7, 30), F(23, 80), F(9, 20)
t, z, M2 = seg_min(a, b, d)
assert t == F(9, 13) and z == (F(3, 10), F(2, 5)) and M2 == QUARTER
u = (F(3, 5), F(4, 5))
assert a * u[0] + d * u[1] == HALF and d * u[0] + b * u[1] == HALF
sq = square_vertices((d, F(0)), u)
upper_unit = square_vertices((-HALF, a + HALF), (F(1), F(0)))
lower_unit = square_vertices((-HALF, -b - HALF), (F(1), F(0)))
nrm = AXES + [u, J(u)]
assert sat_margin(sq, upper_unit, nrm) == 0 and sat_margin(sq, lower_unit, nrm) == 0
assert seg_min(a, b, d - F(1, 1000))[2] < QUARTER < seg_min(a, b, d + F(1, 1000))[2]
OUT['sharp_double_contact'] = 'M^2=1/4 at t=9/13, both SAT margins exactly 0; d-+1/1000 separated'

# Test E: hypothesis d<1/2 is essential (d=1/2: M<1/2 yet the axis square fits).
a, b, d = F(0), F(0), HALF
assert seg_min(a, b, d)[2] < QUARTER
assert avoid_both(a, b, d, F(1), F(0), F(1), F(1), F(1), F(1))
OUT['hypothesis_d_lt_half_essential'] = True

# ---------------------------------------------------------------- Theorem 2
# (2) divided by c and s and summed is the exact identity
#   (ac+ds-1/2)/c + (dc+bs-1/2)/s = g - (w-2d)/(2cs),  w=c+s, 2cs=w^2-1.
for (c, s) in FRAMES:
    if c == 0 or s == 0:
        continue
    for a, b, d in [(F(1, 3), F(1, 7), F(2, 5)), (F(0), F(3, 5), F(9, 20))]:
        g, w = a + b, c + s
        lhs = (a * c + d * s - HALF) / c + (d * c + b * s - HALF) / s
        assert lhs == g - (w - 2 * d) / (2 * c * s) and 2 * c * s == w * w - 1
assert 2 * 64 > 121                       # sqrt2 > 11/8  =>  2(sqrt2-1) > 3/4
V = F(11689, 2500)
SIG = F(3937, 4000)
G4 = V - 4 * SIG
assert G4 == F(3693, 5000) and G4 < F(3, 4) and 4 * G4 * G4 < 3
OUT['gap_budget_constants'] = {'V-4sigma': str(G4), 'lt_3/4': True, 'lt_sqrt3/2': True}

# Auditor strengthening S2 (quantitative count threshold, exact):
# t>=2 forces G > 2(sqrt2-1) by (13); hence t<=1 whenever (G+2)^2 <= 8.
# With four rectangles of height >= h in height <= V:  G <= V-4h.
h_star = F(9618, 10000)
assert (V - 4 * h_star + 2) ** 2 <= 8 and V - 4 * h_star + 2 > 0
assert (V - 4 * F(9617, 10000) + 2) ** 2 > 8        # 0.9618 is essentially the limit
assert h_star < SIG
w_core = 1 / h_star                                  # core side 1/w >= h_star iff w <= 1/h_star
assert w_core == F(5000, 4809)
OUT['strengthening_S2'] = {'height_threshold_for_t_le_1_at_V': str(h_star),
                           'equivalent_width_bound_w<=': str(w_core),
                           'unique_centre_clearance_lower_bound': '(sqrt2-G)/2 >= (sqrt2-3693/5000)/2 at sigma'}
assert (F(3693, 5000) + 2 * F(3378, 10000)) ** 2 <= 2          # (sqrt2-G)/2 >= 0.3378 when G<=3693/5000

# ---------------------------------------------------------------- Corollary (cylinder)
Dm = lambda s: F(s)
boxes = {'upper': [(Dm('0.5'), Dm('0.5001')), (Dm('4.1742'), Dm('4.1744'))],
         'lower': [(Dm('0.5'), Dm('0.5001')), (Dm('2.6115'), Dm('2.6118'))],
         'middle': [(Dm('1.4280'), Dm('1.4283')), (Dm('3.3715'), Dm('3.3718'))]}
Hwall = Dm('0.5001')
k = 1 / (4 * Hwall)
assert k == F(2500, 5001) and k > Dm('0.4999')
Rp = [(Dm('0.001'), Dm('0.9998')), (Dm('3.6746'), Dm('4.674'))]
Rm = [(Dm('0.001'), Dm('0.9998')), (Dm('2.112'), Dm('3.1113'))]
for name, R in (('upper', Rp), ('lower', Rm)):
    bx = boxes[name]
    for m in (0, 1):
        lo, hi = bx[m]
        # R inside [c-k, c+k] for every centre coordinate c in [lo,hi]
        assert hi - k <= R[m][0] and R[m][1] <= lo + k
    assert all(r[1] - r[0] > F(3, 4) for r in R)
# notch hypotheses uniformly on the middle box
X, Yp, Ym = Dm('0.9998'), Rp[1][0], Rm[1][1]
(xl, xh), (yl, yh) = boxes['middle']
dmin, dmax = xl - X, xh - X
amin, amax = Yp - yh, Yp - yl
bmin, bmax = yl - Ym, yh - Ym
assert 0 < dmin <= dmax < HALF and amin >= 0 and bmin >= 0 and Yp - Ym < 1
assert (amax, bmax, dmax) == (Dm('0.3031'), Dm('0.2605'), Dm('0.4285'))
c1, c2_ = (amax + 3 * dmax) / 4, (dmax + 3 * bmax) / 4
assert c1 <= F(159, 400) and c2_ == F(121, 400) and 159 ** 2 + 121 ** 2 == 39922 < 40000
# exact worst-case M^2 over the middle box (monotone in a,b,d separately; the
# corner (amax,bmax,dmax) is not attainable since a+b is constant, so this is an
# upper bound)
_, _, M2box = seg_min(amax, bmax, dmax)
assert M2box < QUARTER
OUT['cylinder'] = {'k': str(k), 'rect_upper': [[str(x) for x in r] for r in Rp],
                   'rect_lower': [[str(x) for x in r] for r in Rm],
                   'd_range': [str(dmin), str(dmax)], 'a_range': [str(amin), str(amax)],
                   'b_range': [str(bmin), str(bmax)], 'a_plus_b': str(Yp - Ym),
                   't=1/4 coefficients': [str(c1), str(c2_)],
                   'exact_M2_upper_bound_over_box': str(M2box),
                   'margin_1/4-M2': str(QUARTER - M2box)}

# ---------------------------------------------------------------- witness
W = json.loads(gshow(f'{MDIR}/RELAXATION_WITNESS_SIMPLE.json'))
L = F(W['L'])
P = [(F(q['x']), F(q['y'])) for q in W['squares']]
U = [(F(q['cos']), F(q['sin'])) for q in W['squares']]
A = sorted(W['near_indices'])
Tset = [i for i in range(17) if i not in A]
sig = F(W['sigma'])
eps, cst = F(1, 64), F(8191, 8192)
assert L == F(46743, 10000) and sig == SIG and len(P) == 17 and len(A) == 10
assert all(dot(u, u) == 1 for u in U) and all(U[i] == (1, 0) for i in A)
bodies = [square_vertices(p, u) for p, u in zip(P, U)]
wall = min(min(x, y, L - x, L - y) for body in bodies for (x, y) in body)
assert wall >= 0                                              # item 1
bars = []
for i in A:
    for sx, sy in ((sig, F(1)), (F(1), sig)):
        bar = square_vertices(P[i], U[i], sx, sy)
        for j in range(17):
            if j != i:
                bars.append(sat_margin(bar, bodies[j], [U[i], J(U[i]), U[j], J(U[j])]))
tpairs = [sat_margin(bodies[i], bodies[j], [U[i], J(U[i]), U[j], J(U[j])])
          for i, j in combinations(Tset, 2)]
s1 = []
for i, j in combinations(A, 2):
    dx, dy = abs(P[j][0] - P[i][0]), abs(P[j][1] - P[i][1])
    s1.append(max(dx + eps * dy, dy + eps * dx) - 1)
s2 = []
for i in A:
    for j in Tset:
        dv = (P[j][0] - P[i][0], P[j][1] - P[i][1])
        c, s = U[j]
        w = abs(c) + abs(s)
        lhs = max(abs(dot(U[j], dv)), abs(dot(J(U[j]), dv)),
                  abs(dv[0]) + eps * abs(dv[1]), abs(dv[1]) + eps * abs(dv[0]))
        s2.append(lhs - (1 + w * cst - abs(abs(c) - abs(s)) * eps) / 2)
widths = sorted([abs(c) + abs(s) for c, s in U], reverse=True)
rank_rhs = 2 + sum(1 / w for w in widths[:3])
assert widths[0] > F(2289, 2000) and widths[1] > F(5479, 5000) and widths[2] > F(21, 20)
assert L >= rank_rhs
orient, circ = [], []
for i, j in combinations(range(17), 2):
    dv = (P[j][0] - P[i][0], P[j][1] - P[i][1])
    thr = (1 + abs(dot(U[i], U[j])) + abs(dot(J(U[i]), U[j]))) / 2
    orient.append(dot(dv, dv) - thr * thr)
    circ.append(point_square_d2(P[j], P[i], U[i]) - QUARTER)
    circ.append(point_square_d2(P[i], P[j], U[j]) - QUARTER)
counts = {'bars': len(bars), 'T_pairs': len(tpairs), 'S1': len(s1), 'S2': len(s2),
          'orientation_distance': len(orient), 'square_incircle': len(circ)}
assert counts == {'bars': 320, 'T_pairs': 21, 'S1': 45, 'S2': 70,
                  'orientation_distance': 136, 'square_incircle': 272}
for name, arr in (('bars', bars), ('T_pairs', tpairs), ('S1', s1), ('S2', s2),
                  ('orientation', orient), ('circle', circ)):
    assert min(arr) >= 0, name
overl = []
for i, j in combinations(range(17), 2):
    g = sat_margin(bodies[i], bodies[j], [U[i], J(U[i]), U[j], J(U[j])])
    if g < 0:
        overl.append([i, j])
assert L < F(46755, 10000)          # 4.6755 < U (registry E1 statement)
# centres of 1,15,7 inside the uniform boxes; 1 and 15 contained in x>=0
for idx, name in ((1, 'upper'), (15, 'lower'), (7, 'middle')):
    assert all(boxes[name][m][0] <= P[idx][m] <= boxes[name][m][1] for m in (0, 1))
assert min(x for x, _ in bodies[1]) >= 0 and min(x for x, _ in bodies[15]) >= 0
# the actual (not core) notch of squares 1,15 around centre 7, for information
Xa = P[1][0] + HALF
a7, b7, d7 = P[1][1] - HALF - P[7][1], P[7][1] - (P[15][1] + HALF), P[7][0] - Xa
M2w = seg_min(a7, b7, d7)[2]
assert M2w < QUARTER
OUT['witness'] = {'L': str(L), 'counts': counts, 'min_wall': str(wall),
                  'min_bar': str(min(bars)), 'min_Tpair': str(min(tpairs)),
                  'min_S1': str(min(s1)), 'min_S2': str(min(s2)),
                  'min_orientation': str(min(orient)), 'min_circle': str(min(circ)),
                  'rank_rhs': str(rank_rhs), 'overlapping_pairs': overl,
                  'actual_notch_1_15_about_7': {'a': str(a7), 'b': str(b7), 'd': str(d7),
                                                'M2': str(M2w)}}

# pair controls at L=46743/10000 with the stated frames
pc = []
for j, fr in ((1, (F(3, 5), F(4, 5))), (15, (F(15, 17), F(8, 17)))):
    mv = square_vertices(P[7], fr)
    ax = square_vertices(P[j], (F(1), F(0)))
    assert all(0 <= x <= L and 0 <= y <= L for x, y in mv + ax)
    m = sat_margin(mv, ax, AXES + [fr, J(fr)])
    assert m > 0
    pc.append({'pair': [7, j], 'frame7': [str(fr[0]), str(fr[1])], 'sat_margin': str(m)})
gap = (P[1][1] - HALF) - (P[15][1] + HALF)
assert gap > 0
pc.append({'pair': [1, 15], 'axis_frames_vertical_gap': str(gap)})
OUT['pair_controls'] = pc

# ---------------------------------------------------------------- old joint cylinder (9,13)
JW = json.loads(gshow('research/master/joint-model-20260924/WITNESS_SIMPLE.json'))
assert sha(gshow('research/master/joint-model-20260924/WITNESS_SIMPLE.json')) == \
    '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'
JL = F(JW['L'])
JP = [(F(q['x']), F(q['y'])) for q in JW['squares']]
rho = F(1, 10000)
p9, p13 = JP[9], JP[13]
H9 = p9[1] + rho
k9 = 1 / (4 * H9)
up = sum(max(abs(p9[m] - p13[m]) + 2 * rho - k9, F(0)) ** 2 for m in (0, 1))
assert up < QUARTER
OUT['old_joint_9_13_cylinder'] = {'squared_margin': str(QUARTER - up), 'H': str(H9)}
# auditor's own analytic certificate for star 10 (top wall + incircle of 7),
# fixed centres of the old joint witness at L=2337/500
p10, p7 = JP[10], JP[7]
H10 = JL - p10[1]
assert H10 >= HALF
k10 = 1 / (4 * H10)
d2 = sum(max(abs(p10[m] - p7[m]) - k10, F(0)) ** 2 for m in (0, 1))
assert d2 < QUARTER and dot((p10[0] - p7[0], p10[1] - p7[1]), (p10[0] - p7[0], p10[1] - p7[1])) >= 1
OUT['old_joint_star10_topwall_certificate'] = {'H': str(H10), 'squared_margin': str(QUARTER - d2)}

# ---------------------------------------------------------------- negative controls on E1V / E1
E = json.loads(gshow('research/master/spatial-structure-20260924/inputs/e1v.json'))
EL = F(E['L'])
EP = [(F(q['x']), F(q['y'])) for q in E['squares']]
EU = [(F(q['cos']), F(q['sin'])) for q in E['squares']]
assert EL == V and all(dot(u, u) == 1 for u in EU)
Eb = [square_vertices(p, u) for p, u in zip(EP, EU)]
assert all(0 <= x <= EL and 0 <= y <= EL for body in Eb for x, y in body)
emin = min(sat_margin(Eb[i], Eb[j], [EU[i], J(EU[i]), EU[j], J(EU[j])])
           for i, j in combinations(range(17), 2))
assert emin >= 0
OUT['E1V_exact_packing'] = {'L': str(EL), 'min_pair_sat_margin': str(emin)}


def sym_images(Lc, pts):
    ims = []
    for f in (lambda x, y: (x, y), lambda x, y: (Lc - x, y), lambda x, y: (x, Lc - y),
              lambda x, y: (Lc - x, Lc - y), lambda x, y: (y, x), lambda x, y: (Lc - y, x),
              lambda x, y: (y, Lc - x), lambda x, y: (Lc - y, Lc - x)):
        ims.append([f(x, y) for x, y in pts])
    return ims


def cylinder_pattern_hits(Lc, pts):
    """triples matching the (4) boxes up to a common vertical translation
    (the corollary uses only the wall x>=0, hence is translation invariant in y)."""
    hits = 0
    for im in sym_images(Lc, pts):
        for i, j, m in product(range(17), repeat=3):
            if len({i, j, m}) < 3:
                continue
            if not (boxes['upper'][0][0] <= im[i][0] <= boxes['upper'][0][1] and
                    boxes['lower'][0][0] <= im[j][0] <= boxes['lower'][0][1] and
                    boxes['middle'][0][0] <= im[m][0] <= boxes['middle'][0][1]):
                continue
            lo = max(boxes[n][1][0] - im[q][1] for n, q in (('upper', i), ('lower', j), ('middle', m)))
            hi = min(boxes[n][1][1] - im[q][1] for n, q in (('upper', i), ('lower', j), ('middle', m)))
            if lo <= hi:
                hits += 1
    return hits


assert cylinder_pattern_hits(EL, EP) == 0
LE = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text())
E1L = F(LE['L'])
E1P = [(F(q['x']), F(q['y'])) for q in LE['squares']]
assert cylinder_pattern_hits(E1L, E1P) == 0
OUT['cylinder_negative_control'] = 'no E1V or E1 (60-digit rationals) triple matches (4) under 8 symmetries and vertical translation'


def rot90(pt):
    return (-pt[1], pt[0])


def notch_checks_on_packing(Pp, Uu):
    """Apply Theorem 1 (author widths and strengthened positive widths) and the
    per-gap / aggregate budget of Theorem 2 to an actual packing, using the
    concentric axis cores (side 1/w, w=|c|+|s|) of all squares as rectangles,
    in all four notch directions.  An actual packing must never violate them."""
    res = {'thm1_instances_author': 0, 'thm1_instances_positive_width': 0,
           'min_M2_minus_quarter': None, 'budget_chains': 0, 'budget_centres': 0,
           'gap_bound_instances': 0}
    cores = []
    for p, u in zip(Pp, Uu):
        h = 1 / (2 * (abs(u[0]) + abs(u[1])))
        cores.append((p, h))
    for rot in range(4):
        def tr(pt, r=rot):
            for _ in range(r):
                pt = rot90(pt)
            return pt
        C = [(tr(p), h) for p, h in cores]
        R = [(p[0] - h, p[0] + h, p[1] - h, p[1] + h) for p, h in C]
        cen = [p for p, _ in C]
        for i, j in product(range(17), repeat=2):
            if i == j:
                continue
            Yp_, Ym_ = R[i][2], R[j][3]
            if Ym_ > Yp_:
                continue
            Xc = min(R[i][1], R[j][1])
            wi, wj = Xc - R[i][0], Xc - R[j][0]
            if wi <= 0 or wj <= 0:
                continue
            author = 2 * wi * wi >= 1 and 2 * wj * wj >= 1
            for m in range(17):
                if m in (i, j):
                    continue
                d = cen[m][0] - Xc
                a = Yp_ - cen[m][1]
                b = cen[m][1] - Ym_
                if 0 < d < HALF and a >= 0 and b >= 0 and a + b < 1:
                    M2 = seg_min(a, b, d)[2]
                    assert M2 >= QUARTER, (rot, i, j, m)
                    res['thm1_instances_positive_width'] += 1
                    res['thm1_instances_author'] += int(author)
                    mm = M2 - QUARTER
                    if res['min_M2_minus_quarter'] is None or mm < res['min_M2_minus_quarter']:
                        res['min_M2_minus_quarter'] = mm
                    # per-gap bound of Theorem 2: g >= sqrt2 - 2d  <=>  (g+2d)^2 >= 2
                    g = a + b
                    assert (g + 2 * d) ** 2 >= 2
                    res['gap_bound_instances'] += 1
        # aggregate budget: anchor X = right edge of core i; chain = cores with
        # left < X <= right (truncated to positive width), vertically ordered.
        for i in range(17):
            Xc = R[i][1]
            chain = sorted([q for q in range(17) if R[q][0] < Xc <= R[q][1]], key=lambda q: R[q][2])
            if len(chain) < 2:
                continue
            gaps = []
            for q1, q2 in zip(chain, chain[1:]):
                assert R[q1][3] <= R[q2][2]       # disjoint cores are vertically ordered
                gaps.append((R[q1][3], R[q2][2]))
            Gs = sum(hi - lo for lo, hi in gaps)
            if not (4 * Gs * Gs < 3):
                continue
            lo_all, hi_all = R[chain[0]][2], R[chain[-1]][3]
            occ = {}
            ds = []
            for m in range(17):
                if m in chain:
                    continue
                x, y = cen[m]
                if Xc < x < Xc + HALF and lo_all <= y <= hi_all:
                    idx = [n for n, (lo, hi) in enumerate(gaps) if lo < y < hi]
                    assert len(idx) == 1              # never at a core height
                    occ[idx[0]] = occ.get(idx[0], 0) + 1
                    ds.append(x - Xc)
            assert all(v == 1 for v in occ.values())
            t = len(ds)
            if t:
                assert 2 * t * t <= (Gs + 2 * sum(ds)) ** 2   # sum(sqrt2-2d) <= G
            res['budget_chains'] += 1
            res['budget_centres'] += t
    res['min_M2_minus_quarter'] = str(res['min_M2_minus_quarter'])
    return res


OUT['E1V_notch_and_budget_negative_control'] = notch_checks_on_packing(EP, EU)
assert OUT['E1V_notch_and_budget_negative_control']['thm1_instances_author'] > 0

# ---------------------------------------------------------------- write
(HERE / 'audit_notch_output.json').write_text(json.dumps(OUT, indent=1, sort_keys=True) + '\n')
print('PASS notch-audit exact checks')
print(json.dumps({k: OUT[k] for k in ('theorem1_equivalence_tests',
                                      'theorem1_sufficiency_explicit_rational_frames',
                                      'E1V_notch_and_budget_negative_control')}, sort_keys=True))
