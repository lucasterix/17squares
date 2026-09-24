"""datasets.py -- every exact version of E1 used by the reconciliation (worker e1-contacts).  Stdlib only.

Canonical indexing: squares 0..16 in the order of archive/legacy_workspace/candidate_data.json
'squares' (0-based; each record's 'i' equals its position, checked).  All loaders return
(L, [(cx, cy, c, s)] * 17) in that order.

  E1_60   the 60-digit decimal data (NOT exactly admissible: c^2 + s^2 != 1), as exact Fractions
  E1      the algebraic E1 at L = U in K (kexact.e1(), from archive root_exact2.py)
  E1R     teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json   (exact rational, L = V)
  E1V     teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json (exact rational, L = V;
          c = (1 - t^2)/(1 + t^2), s = 2t/(1 + t^2) from the stored half-angle tangent t)
  E1V-5, E1V-78   the two variants stored in e1v_certificate.json (square 5 shifted right by dx;
          square 7 moved by the stored displacement along the max-gap (7,8) edge normal)
  E1p, E1pp  flexes of E1 in K defined as in rti/e1_local.py (recomputed here, not imported):
          E1p  = E1 with square 13 translated by -sigma*u, sigma = u.a13 - 1/2 - (2c + s)
                 (its -u edge line passes through the corner (2, 1) of square 9);
          E1pp = E1p with square 4 translated by -g*u, g = (a4 - a13').u - 1 (flush onto 13).
  TI-S1, TI-S2  flexes of E1V as in void-couple/check_ti.py C3 (recomputed here): S1 = square 13
          slid along u to the lower end of its free range; S2 = S1 with square 4 slid along u to the
          lower end of its free range.
"""
from fractions import Fraction as Fr
import json
import os

import kexact
import geom

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = kexact.ROOT
P60 = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')
PE1R = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
PE1V = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'struct-extremal', 'e1v_certificate.json')
V_SIDE = Fr(11689, 2500)


def load_60():
    d = json.load(open(P60, encoding='utf-8'))
    for pos, s in enumerate(d['squares']):
        assert s['i'] == pos
    sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    return Fr(d['L']), sq, Fr(d['t0'])


def load_e1():
    E = kexact.e1()
    return E['L'], list(E['sq'])


def load_e1r():
    d = json.load(open(PE1R, encoding='utf-8'))
    assert Fr(d['L']) == V_SIDE
    sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    return Fr(d['L']), sq


def _rot_from_tan(t):
    t = Fr(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def load_e1v():
    d = json.load(open(PE1V, encoding='utf-8'))
    assert Fr(d['V']) == V_SIDE
    sq = []
    for pos, s in enumerate(d['squares_E1V']):
        assert s['i'] == pos
        c, sn = _rot_from_tan(s['half_angle_tangent'])
        sq.append((Fr(s['cx']), Fr(s['cy']), c, sn))
    return V_SIDE, sq, d


def e1v_variants():
    L, sq, d = load_e1v()
    out = {}
    dx = Fr(d['variants']['E1V-5']['dx'])
    s5 = list(sq)
    q = s5[5]
    s5[5] = (q[0] + dx, q[1], q[2], q[3])
    out['E1V-5'] = (L, s5)
    disp = Fr(d['variants']['E1V-78']['displacement_along_normal'])
    # max-gap edge normal of the pair (7, 8), oriented from 7 towards 8
    V = [geom.verts(x) for x in sq]
    best = None
    for o, qq in ((7, 8), (8, 7)):
        for F in range(4):
            m = min(geom.margins(sq, V, o, F, qq))
            if best is None or m > best[0]:
                best = (m, o, F)
    g, o, F = best
    n = geom.normals(sq[o])[F]
    if o == 7:          # 8 lies on the +n side of 7: move 7 along +n
        direction = n
    else:               # 7 lies on the +n side of 8: move 7 along -n
        direction = (-n[0], -n[1])
    s78 = list(sq)
    q = s78[7]
    s78[7] = (q[0] + disp * direction[0], q[1] + disp * direction[1], q[2], q[3])
    out['E1V-78'] = (L, s78)
    out['_E1V78_gap_before'] = g
    return out


def e1_flexes():
    L, sq = load_e1()
    c, s = sq[13][2], sq[13][3]
    assert (c - sq[4][2]).is_zero() and (s - sq[4][3]).is_zero()
    x13, y13 = sq[13][0], sq[13][1]
    sigma = c * x13 + s * y13 - Fr(1, 2) - 2 * c - s
    s1 = list(sq)
    s1[13] = (x13 - sigma * c, y13 - sigma * s, c, s)
    x4, y4 = sq[4][0], sq[4][1]
    g = (x4 - s1[13][0]) * c + (y4 - s1[13][1]) * s - 1
    s2 = list(s1)
    s2[4] = (x4 - g * c, y4 - g * s, c, s)
    return {'E1p': (L, s1), 'E1pp': (L, s2), '_sigma': sigma, '_g4': g}


# ----------------------------------------------------------------------------- free slide (rational data)
def _proj(P, n):
    vals = [p[0] * n[0] + p[1] * n[1] for p in P]
    return min(vals), max(vals)


def collision_interval(P, Q, u):
    """open interval of t for which int(P + t u) meets int(Q) (P, Q convex polygons given by vertices,
    exact rationals); None if empty.  SAT: interiors meet iff every edge-normal projection overlaps
    with positive length; each such condition is an open interval in t (or all t / no t)."""
    lo, hi = None, None
    for R in (P, Q):
        for k in range(4):
            A, B = R[k], R[(k + 1) % 4]
            n = (B[1] - A[1], A[0] - B[0])
            p0, p1 = _proj(P, n)
            q0, q1 = _proj(Q, n)
            ku = u[0] * n[0] + u[1] * n[1]
            if ku == 0:
                if not (p0 < q1 and q0 < p1):
                    return None
                continue
            # overlap iff q0 - p1 < t*ku < q1 - p0
            a, b = (q0 - p1) / ku, (q1 - p0) / ku
            if ku < 0:
                a, b = b, a
            lo = a if lo is None else max(lo, a)
            hi = b if hi is None else min(hi, b)
    if lo is None or lo < hi:
        return (lo, hi)
    return None


def free_slide(L, sq, k, u):
    P = geom.verts(sq[k])
    tmin, tmax = None, None
    for j in range(len(sq)):
        if j == k:
            continue
        iv = collision_interval(P, geom.verts(sq[j]), u)
        if iv is None:
            continue
        a, b = iv
        assert a is not None and not (a < 0 < b), 'overlap at t = 0'
        if b <= 0:
            tmin = b if tmin is None else max(tmin, b)
        else:
            tmax = a if tmax is None else min(tmax, a)
    for ax in (0, 1):
        if u[ax] != 0:
            vals = [p[ax] for p in P]
            t1, t2 = -min(vals) / u[ax], (L - max(vals)) / u[ax]
            if u[ax] < 0:
                t1, t2 = t2, t1
            tmin = t1 if tmin is None else max(tmin, t1)
            tmax = t2 if tmax is None else min(tmax, t2)
    return tmin, tmax


def ti_flexes():
    L, sq, _ = load_e1v()
    u13 = (sq[13][2], sq[13][3])
    r13 = free_slide(L, sq, 13, u13)
    s1 = list(sq)
    q = s1[13]
    s1[13] = (q[0] + r13[0] * u13[0], q[1] + r13[0] * u13[1], q[2], q[3])
    u4 = (sq[4][2], sq[4][3])
    r4 = free_slide(L, s1, 4, u4)
    s2 = list(s1)
    q = s2[4]
    s2[4] = (q[0] + r4[0] * u4[0], q[1] + r4[0] * u4[1], q[2], q[3])
    r4_orig = free_slide(L, sq, 4, u4)
    return {'TI-S1': (L, s1), 'TI-S2': (L, s2), '_range13': r13, '_range4_after': r4, '_range4': r4_orig}
