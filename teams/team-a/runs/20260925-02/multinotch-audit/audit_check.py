#!/usr/bin/env python3
"""Non-author exact checks for the MULTI-NOTCH audit (Team A run 20260925-02).

Independent code: does not import or copy the master's check.py.
Exact Fraction arithmetic throughout.  Sections marked SAMPLE are finite
deterministic consistency samples (COMPUTED), not continuum proofs.
Replay: /opt/homebrew/bin/python3 audit_check.py   (never with -O)
"""
from fractions import Fraction as F
import random, json, sys
assert __debug__, "do not run with -O"

HALF, QUART = F(1, 2), F(1, 4)

def dot(v, w): return v[0]*w[0] + v[1]*w[1]

def seg_min(v, w):
    """exact min |tv+(1-t)w|^2 over t in [0,1]; returns (t, point, sq)."""
    if v == w: return F(1), v, dot(v, v)
    dx = (v[0]-w[0], v[1]-w[1]); den = dot(dx, dx)
    t = -dot(w, dx)/den
    t = min(F(1), max(F(0), t))
    z = (w[0]+t*dx[0], w[1]+t*dx[1])
    return t, z, dot(z, z)

def pair_min(V):
    best = None
    for i in range(len(V)):
        for j in range(i, len(V)):
            r = seg_min(V[i], V[j])
            if best is None or r[2] < best[0]: best = (r[2], r[1], V[i], V[j], r[0])
    return best

def hull(P):  # Andrew monotone chain, exact
    P = sorted(set(P))
    if len(P) <= 2: return P
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def hull_min(V):
    H = hull(V)
    if len(H) == 1: return dot(H[0], H[0])
    return min(seg_min(H[i], H[(i+1) % len(H)])[2] for i in range(len(H)))

def pyth(t):  # rational unit vector in closed first quadrant, t in [0,1]
    return ((1-t*t)/(1+t*t), 2*t/(1+t*t))

def square_poly(p, u):
    c, s = u; e1, e2 = (c, s), (-s, c)
    return [(p[0]+(i*e1[0]+j*e2[0])/2, p[1]+(i*e1[1]+j*e2[1])/2)
            for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def interiors_meet(sq, u, rect):
    """exact SAT: convex polygon interiors intersect iff every candidate axis
    has open-overlapping projections (axes: x, y, e1, e2)."""
    (x0, x1), (y0, y1) = rect
    R = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    c, s = u
    for ax in ((F(1), F(0)), (F(0), F(1)), (c, s), (-s, c)):
        a = [dot(ax, q) for q in sq]; b = [dot(ax, q) for q in R]
        if not (max(min(a), min(b)) < min(max(a), max(b))): return False
    return True

def world_notch(D, d, al, be, w1, h1, w2, h2):
    """centre at origin. al = clearance on the +side (up for W/E, east for S/N),
    be = clearance on the -side. Returns (rectangles, vectors from the
    quarter-turn normal form)."""
    if D == 'W':
        R = [((-d-w1, -d), (al, al+h1)), ((-d-w2, -d), (-be-h2, -be))]; V = [(al, d), (d, be)]
    elif D == 'E':   # rotation by pi: up <-> down
        R = [((d, d+w1), (al, al+h1)), ((d, d+w2), (-be-h2, -be))]; V = [(be, d), (d, al)]
    elif D == 'S':   # rotation by -pi/2: west -> up
        R = [((al, al+h1), (-d-w1, -d)), ((-be-h2, -be), (-d-w2, -d))]; V = [(be, d), (d, al)]
    elif D == 'N':   # rotation by +pi/2: east -> up
        R = [((al, al+h1), (d, d+w1)), ((-be-h2, -be), (d, d+w2))]; V = [(al, d), (d, be)]
    return R, V

out = {}
# ---------------------------------------------------------------- 1. control
a, b, d = F(7, 30), F(23, 80), F(451, 1000)
assert 0 < d < HALF and a >= 0 and b >= 0 and a + b < 1
u1, u2 = (F(3, 5), F(4, 5)), (F(4, 5), F(3, 5))
RL, VL = world_notch('W', d, a, b, F(1, 100), F(1, 100), F(1, 100), F(1, 100))
RR, VR = world_notch('E', d, a, b, F(1, 100), F(1, 100), F(1, 100), F(1, 100))
assert VL == [(a, d), (d, b)] and VR == [(b, d), (d, a)]
# the four rectangles as printed in MULTI_NOTCH.tex
printed = [((-d-F(1,100), -d), (a, a+F(1,100))), ((-d-F(1,100), -d), (-b-F(1,100), -b)),
           ((d, d+F(1,100)), (-b-F(1,100), -b)), ((d, d+F(1,100)), (a, a+F(1,100)))]
assert sorted(printed) == sorted(RL + RR)
for i in range(4):
    for j in range(i+1, 4):
        (p0, p1), (q0, q1) = printed[i]; (r0, r1), (s0, s1) = printed[j]
        assert not (max(p0, r0) < min(p1, r1) and max(q0, s0) < min(q1, s1))
m1 = [dot(v, u1) - HALF for v in VL]; m2 = [dot(v, u2) - HALF for v in VR]
assert m1 == [F(1, 1250), F(3, 5000)] and m2 == [F(3, 5000), F(1, 1250)]
z = ((a+d)/2, (a+d)/2)
assert z == (F(2053, 6000), F(2053, 6000)) and dot(z, z) == F(4214809, 18000000) < QUART
# own independent route: (a,d).u>=1/2 and (d,a).u>=1/2 add to (a+d)(c+s)>=1,
# impossible because c+s<=sqrt2 and 2(a+d)^2<1.
assert 2*(a+d)**2 < 1 and 2*(a+d)**2 == F(4214809, 4500000)
pm = pair_min(VL + VR)
assert pm[0] <= F(4214809, 18000000) and hull_min(VL + VR) == pm[0]
# direct geometry (SAMPLE at the two displayed frames): u1 avoids the left notch,
# u2 avoids the right notch, each fails the other notch.
sq1, sq2 = square_poly((0, 0), u1), square_poly((0, 0), u2)
assert not any(interiors_meet(sq1, u1, r) for r in RL)
assert not any(interiors_meet(sq2, u2, r) for r in RR)
assert any(interiors_meet(sq1, u1, r) for r in RR)
assert any(interiors_meet(sq2, u2, r) for r in RL)
out['control'] = {'margins_left_u1': [str(x) for x in m1], 'margins_right_u2': [str(x) for x in m2],
                  'cross_midpoint_sq': str(dot(z, z)), 'strict_margin': str(QUART - dot(z, z)),
                  'two_(a+d)^2': str(2*(a+d)**2), 'exact_hull_dist_sq': str(pm[0]), 'hull_pair': [[str(x) for x in pm[2]], [str(x) for x in pm[3]]], 'pair_min_equals_hull_min': True,
                  'direct_SAT_at_displayed_frames': 'pass'}

# ------------------------------------ 2. SAMPLE: quarter-turn normal forms
ds = [F(1, 10), F(1, 4), F(2, 5), F(451, 1000), F(49, 100)]
cl = [F(0), F(1, 10), F(7, 30), F(23, 80), F(2, 5), F(3, 5)]
sizes = [(F(1, 100), F(1, 100), F(1, 100), F(1, 100)), (F(1), F(1, 3), F(2), F(1, 50))]
frames = [pyth(F(k, 20)) for k in range(21)]
agree = mism_reflect = tested = ineq_true = 0
for D in 'WESN':
    for dd in ds:
        for al in cl:
            for be in cl:
                if al + be >= 1: continue
                for sz in sizes:
                    R, V = world_notch(D, dd, al, be, *sz)
                    for u in frames:
                        sq = square_poly((0, 0), u)
                        geo = not any(interiors_meet(sq, u, r) for r in R)
                        ineq = all(dot(v, u) >= HALF for v in V)
                        assert geo == ineq, (D, dd, al, be, sz, u)
                        tested += 1; ineq_true += ineq
                        if D == 'E':   # unswapped reflection pitfall
                            wrong = all(dot(v, u) >= HALF for v in [(al, dd), (dd, be)])
                            mism_reflect += (wrong != geo)
# equality contacts: frames exactly on the boundary of (1)
eq_cases = 0
for D in 'WESN':
    u = (F(3, 5), F(4, 5)); dd = F(9, 20)
    # choose clearances so that both inequalities of the normal form are equalities
    A = (HALF - dd*u[1])/u[0]; B = (HALF - dd*u[0])/u[1]   # normal-form a, b
    al, be = {'W': (A, B), 'N': (A, B), 'E': (B, A), 'S': (B, A)}[D]
    R, V = world_notch(D, dd, al, be, F(1, 100), F(1, 100), F(1, 100), F(1, 100))
    assert [dot(v, u) for v in V] == [HALF, HALF]
    sq = square_poly((0, 0), u)
    assert not any(interiors_meet(sq, u, r) for r in R)          # contact is allowed
    # shrinking one clearance by 1/1000 must create interior overlap
    R2, V2 = world_notch(D, dd, al - F(1, 1000), be, F(1, 100), F(1, 100), F(1, 100), F(1, 100))
    assert any(interiors_meet(sq, u, r) for r in R2) and not all(dot(v, u) >= HALF for v in V2)
    eq_cases += 1
out['frame_sample'] = {'tested': tested, 'geometry_equals_inequalities': tested,
                       'feasible_cases': ineq_true, 'equality_contact_cases': eq_cases,
                       'unswapped_reflection_mismatches_E': mism_reflect}
assert mism_reflect > 0

# ----------------------- 3. SAMPLE: segment min == hull distance, supporting face
rng = random.Random(20260925)
def rq(lo, hi, den=97): return lo + (hi - lo)*F(rng.randrange(den+1), den)
hull_ok = nec_ok = 0
for trial in range(400):
    m = rng.randrange(1, 5); V = []
    for _ in range(m):
        dd = rq(F(1, 50), F(49, 100)); al = rq(F(0), F(9, 10)); be = rq(F(0), F(99, 100) - al)
        V += [(al, dd), (dd, be)]
    if trial % 50 == 0: V += [V[0]]                       # repeated vectors
    if trial % 50 == 1: V = [(F(1, 5), F(1, 5)), (F(2, 5), F(2, 5)), (F(3, 10), F(3, 10))]  # collinear through 0
    if trial % 50 == 2: V = [(F(3, 10), F(3, 10))]        # single point (a=d=b)
    sq, zz, v, w, t = pair_min(V)
    assert sq == hull_min(V); hull_ok += 1
    assert all(dot(x, zz) >= dot(zz, zz) for x in V)       # variational / supporting line
    assert zz[0] >= 0 and zz[1] >= 0 and zz != (0, 0)
    for u in frames:                                       # necessity direction on samples
        if all(dot(x, u) >= HALF for x in V): assert sq >= QUART; nec_ok += 1
out['hull_sample'] = {'instances': hull_ok, 'feasible_frame_hits_all_with_dist_ge_half': nec_ok}

# ------------------------------- 4. weak vs strict: equality is not a certificate
v, w = (F(7, 30), F(9, 20)), (F(9, 20), F(23, 80))
t, zz, sq = seg_min(v, w)
assert sq == QUART and zz == (F(3, 10), F(2, 5))
u = (2*zz[0], 2*zz[1]); assert dot(u, u) == 1 and dot(v, u) == HALF == dot(w, u)
out['equality_case'] = {'sq': str(sq), 'contact_frame': [str(u[0]), str(u[1])],
                        'note': '|z|=1/2 gives rational feasible frame 2z; not a certificate'}

# ------------------------------------------ 5. negative control E1 is untouched
out['scope'] = 'Rectangular obstacles at one prescribed centre; no packing, no L-domain claim.'
print(json.dumps(out, indent=1))
print('PASS multinotch audit checks')
