"""Exact (Fraction) version of the SN-REDOCK rigid expansion, version sn_exact_expand_v1.

Mirrors sn_redock_v1.js exactly, in rational arithmetic, for controls (stage0_c1_rigid_v1.py, stage0_m4_v1.py):
  group q: members i with exact offsets o_i and exact unit frames (cos_i, sin_i);
  parameters: translation (X, Y) rational, rotation (c, s) rational with c^2 + s^2 = 1 exactly, D4 element d in 0..7
  (r = d & 3 quarter turns, f = d >> 2 reflection y -> -y applied first);
  centre_i = (X, Y) + Rot(c, s) M(d) o_i,   frame_i = Rot(c, s) (cos_i, s_f sin_i),  s_f = (-1)^f
  (the frame omits the r quarter turns: a unit square is invariant under Rot(pi/2), see sn_redock_v1.js).
Also: exact vertices, exact separating-axis gap (weak separation <=> disjoint interiors), containment.
"""
import json
from fractions import Fraction as F


def rational_rotation(t):
    """Unit rotation with half-angle tangent t (rational): cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2)."""
    t = F(t)
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    if c * c + s * s != 1:
        raise ValueError('non-unit rotation')
    return c, s


def d4_apply(ox, oy, d):
    if not 0 <= d <= 7:
        raise ValueError('bad D4 element')
    if (d >> 2) & 1:
        oy = -oy
    for _ in range(d & 3):
        ox, oy = -oy, ox
    return ox, oy


def load_pieces_exact(path):
    d = json.load(open(path))
    groups = []
    for g in d['groups']:
        groups.append({'members': g['members'], 'gx': F(g['gx']), 'gy': F(g['gy']),
                       'sq': [(s['label'], F(s['ox']), F(s['oy']), F(s['cos']), F(s['sin'])) for s in g['squares']]})
    return d['n'], groups


def expand_group(sq, X, Y, c, s, d):
    if c * c + s * s != 1:
        raise ValueError('non-unit rotation')
    sg = -1 if (d >> 2) & 1 else 1
    out = {}
    for (lab, ox, oy, ci, si) in sq:
        mx, my = d4_apply(ox, oy, d)
        x = X + c * mx - s * my
        y = Y + s * mx + c * my
        cr, sr = ci, sg * si
        out[lab] = (x, y, c * cr - s * sr, s * cr + c * sr)
    return out


def expand(n, groups, params):
    """params: list per group of (X, Y, c, s, d).  Returns the list of n exact poses (x, y, cos, sin) by label."""
    poses = [None] * n
    for g, (X, Y, c, s, d) in zip(groups, params):
        for lab, q in expand_group(g['sq'], X, Y, c, s, d).items():
            poses[lab] = q
    if any(p is None for p in poses):
        raise ValueError('missing label')
    return poses


def vertices(q):
    x, y, c, s = q
    h = F(1, 2)
    return [(x + c * a - s * b, y + s * a + c * b) for a in (-h, h) for b in (-h, h)]


def sat_gap(qi, qj):
    """max over the 4 edge normals of the separating gap; >= 0 iff the interiors are disjoint (exact)."""
    Pi, Pj = vertices(qi), vertices(qj)
    best = None
    for (c, s) in (qi[2:], qj[2:]):
        for nx, ny in ((c, s), (-s, c)):
            a = [nx * x + ny * y for x, y in Pi]
            b = [nx * x + ny * y for x, y in Pj]
            g = max(min(b) - max(a), min(a) - max(b))
            best = g if best is None or g > best else best
    return best


def contained(q, L):
    return all(0 <= x <= L and 0 <= y <= L for x, y in vertices(q))
