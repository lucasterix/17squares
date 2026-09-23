"""geom.py -- exact contact geometry for unit-square packings (worker e1-contacts).

Works over Fraction (rational data) or kexact.K (the algebraic E1).  Python stdlib only.

Conventions (identical to cons-e1local/e1_contacts.py and rti/kfield.py; verified by the replay):
  square i = (cx, cy, c, s), c^2 + s^2 = 1 (checked exactly), u = (c, s), v = (-s, c);
  vertex k = centre + (e*u + d*v)/2, (e, d) = (-1,-1), (1,-1), (1,1), (-1,1) for k = 0, 1, 2, 3;
  face F0 normal +u, F1 +v, F2 -u, F3 -v (the edge line of face F of square o is {n_F.(z - a_o) = 1/2});
  margin m(o, F, q, k) = n_F.(P_{q,k} - a_o) - 1/2  (vertex k of square q against face F of square o);
  line gap  lg(o, F, q) = min_k m(o, F, q, k)   (= SAT projection gap along n_F);
  pair gap  gamma(i, j) = max over the 8 (o, F), o in {i, j}, q the other square, of lg(o, F, q).
  Interiors disjoint <=> gamma >= 0; closed squares intersect <=> gamma <= 0  (separating-axis theorem,
  edge normals of two convex polygons suffice).  CLOSED CONTACT (C1) <=> gamma == 0.
  wall margins of vertex (x, y): x, y, L - x, L - y (walls 'x=0', 'y=0', 'x=L', 'y=L').
"""
from fractions import Fraction as Fr

HALF = Fr(1, 2)
EDK = ((-1, -1), (1, -1), (1, 1), (-1, 1))
FACES = ('F0(+u)', 'F1(+v)', 'F2(-u)', 'F3(-v)')
WALLS = ('x=0', 'y=0', 'x=L', 'y=L')


def sgn(x):
    if isinstance(x, Fr) or isinstance(x, int):
        return (x > 0) - (x < 0)
    return x.sign()


def verts(q):
    cx, cy, c, s = q
    return [(cx + (e * c - d * s) * HALF, cy + (e * s + d * c) * HALF) for e, d in EDK]


def normals(q):
    c, s = q[2], q[3]
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def tangents(q):
    """unit tangent of face F (counter-clockwise along the boundary)."""
    c, s = q[2], q[3]
    return [(-s, c), (-c, -s), (s, -c), (c, s)]


def margins(sq, V, o, F, q):
    cx, cy = sq[o][0], sq[o][1]
    nx, ny = normals(sq[o])[F]
    return [nx * (px - cx) + ny * (py - cy) - HALF for (px, py) in V[q]]


def wall_values(L, V, i):
    out = []
    for k, (x, y) in enumerate(V[i]):
        out.append((k, 'x=0', x))
        out.append((k, 'y=0', y))
        out.append((k, 'x=L', L - x))
        out.append((k, 'y=L', L - y))
    return out


def pair_analysis(sq, V, i, j, enclose=None):
    """exact analysis of the pair (i, j).  Returns dict with
       lines: list over the 8 (o, F): owner, face, other, signs of the 4 margins, and optional enclosures;
       sep: list of (o, F) that weakly separate (all margins >= 0);
       gamma_sign: sign of gamma (exact); active: (o, F, tight vertex list) with all margins >= 0 and
       some margin == 0 (active separating faces, 'C4'); first_zm: the archive/rti convention."""
    lines = []
    for o, q in ((i, j), (j, i)):
        for F in range(4):
            m = margins(sq, V, o, F, q)
            sg = [sgn(x) for x in m]
            ent = {'owner': o, 'face': F, 'other': q, 'signs': sg, 'm': m}
            if enclose is not None:
                ent['enc'] = [enclose(x) for x in m]
            lines.append(ent)
    sep = [ln for ln in lines if min(ln['signs']) >= 0]
    pos = [ln for ln in sep if min(ln['signs']) > 0]
    if pos:
        gs = 1
    elif sep:
        gs = 0
    else:
        gs = -1
    active = [ln for ln in sep if min(ln['signs']) == 0]
    first = sep[0] if sep else None      # enumeration order: owner i faces F0..F3, then owner j
    return {'lines': lines, 'sep': sep, 'gamma_sign': gs, 'active': active,
            'first_zm': (first is not None and min(first['signs']) == 0),
            'any_zm': any(min(ln['signs']) == 0 for ln in sep)}


def contact_set(sq, V, a_line, b):
    """for an active separating face (a_line of square a) and the other square b with zero-margin
    vertices Z: the closed intersection of the two squares lies on the edge line; it is the
    intersection of a's edge segment (tangential coordinate in [-1/2, 1/2]) with conv(Z).
    Returns ('point'|'segment'|'none', tangential interval (lo, hi))."""
    o, F = a_line['owner'], a_line['face']
    cx, cy = sq[o][0], sq[o][1]
    tx, ty = tangents(sq[o])[F]
    zs = [k for k, g in enumerate(a_line['signs']) if g == 0]
    ts = [tx * (V[b][k][0] - cx) + ty * (V[b][k][1] - cy) for k in zs]
    tmin = ts[0]
    tmax = ts[0]
    for x in ts[1:]:
        if sgn(x - tmin) < 0:
            tmin = x
        if sgn(x - tmax) > 0:
            tmax = x
    lo = tmin if sgn(tmin + HALF) > 0 else -HALF + 0 * tmin
    hi = tmax if sgn(HALF - tmax) > 0 else HALF + 0 * tmax
    d = sgn(hi - lo)
    kind = 'segment' if d > 0 else ('point' if d == 0 else 'none')
    return kind, (lo, hi), zs
