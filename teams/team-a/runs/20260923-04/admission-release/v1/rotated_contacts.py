"""Rotated exact-contact fixtures with independent exact certificates (Fraction only).

Usage: /opt/homebrew/bin/python3 rotated_contacts.py [--write DIR]
Prints a short certificate summary; exit 0 iff every certificate holds, 1 otherwise.
With --write DIR it also writes the fixtures as candidate JSON files (canonical
'p/q' strings) into DIR.

Nothing here imports or copies the producer's code. There is no `assert`, so the
decisions are identical with or without -O (never run it with -O anyway).

Geometry (derived here; see REPORT.txt, section 'Certificates'):
  square S(a,c,s) = { a + (e*u + d*v)/2 : e,d in [-1,1] },  u=(c,s), v=(-s,c), c^2+s^2=1.
  z in S  <=>  |(z-a).u| <= 1/2 and |(z-a).v| <= 1/2   (u,v orthonormal);
  z in int S <=> both inequalities strict.
  For a unit vector n, the projection of S on n is [a.n - h(n), a.n + h(n)] with
  h(n) = (|u.n| + |v.n|)/2, so the projected gap is g(n) = |(a_j-a_i).n| - h_i(n) - h_j(n).
  CERT-SEP: g(n) >= 0 for some n != 0  ==>  int S_i and int S_j are disjoint
    (an interior point projects into the OPEN projection interval, and the two open
    intervals are disjoint when g(n) >= 0).
  CERT-CONTACT: CERT-SEP plus an exact point z in both closed squares.
  CERT-OVERLAP: an exact point z strictly inside both squares.
  CERT-WALL: an exact vertex with a coordinate outside [0,L].
  CERT-IN: all four vertices in [0,L]^2 (the square is their convex hull, the box is convex).
"""
from fractions import Fraction as F
import json
import os
import sys

HALF = F(1, 2)
DELTA = F(1, 10**30)

# Rational rotations (c, s): P = (4/5, 3/5), Q = (12/13, 5/13), axis-aligned = (1, 0).
P = (F(4, 5), F(3, 5))
Q = (F(12, 13), F(5, 13))
AX = (F(1), F(0))

L = F(6)


def base_squares():
    sq = []
    for k in range(6):                                   # 0..5: bottom row, axis-aligned
        sq.append((F(2*k+1, 2), F(1, 2)) + AX)
    for k in range(5):                                   # 6..10: second row, axis-aligned
        sq.append((F(2*k+1, 2), F(3, 2)) + AX)
    sq.append((F(7, 10), F(27, 10)) + P)                 # 11: P2, left-wall vertex, vertex on 6
    sq.append((F(139, 26), F(139, 26)) + Q)              # 12: Q2, right- and top-wall vertices
    sq.append((F(129, 50), F(193, 50)) + AX)             # 13: A12, corner on an edge of 14
    sq.append((F(39, 20), F(27, 10)) + P)                # 14: P1, edge-edge with 11, vertex on 7
    sq.append((F(809, 260), F(363, 130)) + Q)            # 15: Q1, vertex of 14 on its edge
    sq.append((F(1059, 260), F(453, 130)) + AX)          # 16: A13, corner on an edge of 15
    return sq


# Designated rotated exact contacts: (i, j, exact common point, kind, which owner's axes separate)
CONTACTS = [
    (6, 11, (F(3, 5), F(2)), 'rotated vertex of 11 on axis edge of 6', 'i'),
    (7, 14, (F(37, 20), F(2)), 'rotated vertex of 14 on axis edge of 7', 'i'),
    (11, 14, None, 'rotated edge-edge, same angle, shared segment of length 1/4', 'both'),
    (13, 14, (F(52, 25), F(84, 25)), 'axis corner of 13 on rotated edge of 14', 'j-only'),
    (14, 15, (F(53, 20), F(13, 5)), 'rotated vertex of 14 on edge of 15 (different angle)', 'j-only'),
    (15, 16, (F(929, 260), F(194, 65)), 'axis corner of 16 on rotated edge of 15', 'i-only'),
]
# Wall contacts of rotated squares: (square, exact vertex, wall)
WALL_CONTACTS = [
    (11, (F(0), F(14, 5)), 'x=0'),
    (12, (F(6), F(66, 13)), 'x=L'),
    (12, (F(73, 13), F(6)), 'y=L'),
]


def frame(q):
    x, y, c, s = q
    return (x, y), (c, s), (-s, c)


def dot(p, q):
    return p[0]*q[0] + p[1]*q[1]


def sub(p, q):
    return (p[0]-q[0], p[1]-q[1])


def vertices(q):
    a, u, v = frame(q)
    return [(a[0] + (e*u[0] + d*v[0])/2, a[1] + (e*u[1] + d*v[1])/2)
            for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def h(q, n):
    _, u, v = frame(q)
    return (abs(dot(u, n)) + abs(dot(v, n)))/2


def gap(qi, qj, n):
    return abs(dot(sub(frame(qj)[0], frame(qi)[0]), n)) - h(qi, n) - h(qj, n)


def axes(q):
    _, u, v = frame(q)
    return [u, v]


def pair_gaps(qi, qj):
    gi = [gap(qi, qj, n) for n in axes(qi)]
    gj = [gap(qi, qj, n) for n in axes(qj)]
    return gi, gj


def in_closed(q, z):
    a, u, v = frame(q)
    d = sub(z, a)
    return abs(dot(d, u)) <= HALF and abs(dot(d, v)) <= HALF


def in_open(q, z):
    a, u, v = frame(q)
    d = sub(z, a)
    return abs(dot(d, u)) < HALF and abs(dot(d, v)) < HALF


def clip(poly, q):
    """Exact Sutherland-Hodgman clip of a convex polygon by the closed square q."""
    a, u, v = frame(q)
    for n in (u, v, (-u[0], -u[1]), (-v[0], -v[1])):
        # keep points with (z-a).n <= 1/2
        f = [dot(sub(z, a), n) - HALF for z in poly]
        out = []
        m = len(poly)
        for k in range(m):
            p1, p2, f1, f2 = poly[k], poly[(k+1) % m], f[k], f[(k+1) % m]
            if f1 <= 0:
                out.append(p1)
            if (f1 < 0 < f2) or (f2 < 0 < f1):
                t = f1/(f1-f2)
                out.append((p1[0] + t*(p2[0]-p1[0]), p1[1] + t*(p2[1]-p1[1])))
        poly = out
        if not poly:
            return []
    return poly


def overlap_point(qi, qj):
    poly = clip(vertices(qi), qj)
    if len(poly) < 3:
        return None
    z = (sum(p[0] for p in poly)/len(poly), sum(p[1] for p in poly)/len(poly))
    return z if (in_open(qi, z) and in_open(qj, z)) else None


def certify(sq, Lval):
    """Independent exact classification. Returns dict with walls, overlaps, contacts."""
    res = {'n': len(sq), 'wall_bad': [], 'wall_zero': [], 'sep_fail': [], 'overlaps': [],
           'min_wall_margin': None}
    for k, q in enumerate(sq):
        for z in vertices(q):
            m = min(z[0], z[1], Lval - z[0], Lval - z[1])
            res['min_wall_margin'] = m if res['min_wall_margin'] is None else min(res['min_wall_margin'], m)
            if m < 0:
                res['wall_bad'].append((k, z))
            elif m == 0:
                res['wall_zero'].append((k, z))
    for i in range(len(sq)):
        for j in range(i+1, len(sq)):
            gi, gj = pair_gaps(sq[i], sq[j])
            if max(gi + gj) < 0:
                res['sep_fail'].append((i, j))
                z = overlap_point(sq[i], sq[j])
                if z is not None:
                    res['overlaps'].append((i, j, z))
    return res


def move(sq, k, d):
    out = list(sq)
    x, y, c, s = out[k]
    out[k] = (x + d[0], y + d[1], c, s)
    return out


def scale(vec, t):
    return (vec[0]*t, vec[1]*t)


def perturbations(sq):
    """1e-30 moves into each designated contact; expected (reason, index) for each."""
    uP, uQ = (P[0], P[1]), (Q[0], Q[1])
    return [
        ('X_6_11', move(sq, 6, (F(0), DELTA)), ('interior overlap', [6, 11])),
        ('X_7_14', move(sq, 7, (F(0), DELTA)), ('interior overlap', [7, 14])),
        ('X_11_14', move(sq, 11, scale(uP, DELTA)), ('interior overlap', [11, 14])),
        ('X_13_14', move(sq, 13, scale(uP, -DELTA)), ('interior overlap', [13, 14])),
        ('X_14_15', move(sq, 15, scale(uQ, -DELTA)), ('interior overlap', [14, 15])),
        ('X_15_16', move(sq, 16, scale(uQ, -DELTA)), ('interior overlap', [15, 16])),
        ('W_11_left', move(sq, 11, (-DELTA, F(0))), ('wall violation', 11)),
        ('W_12_right', move(sq, 12, (DELTA, F(0))), ('wall violation', 12)),
        ('W_12_top', move(sq, 12, (F(0), DELTA)), ('wall violation', 12)),
    ]


# The eight symmetries of [0,L]^2: point map and linear part (applied to (c,s)).
def symmetries(Lval):
    return [
        ('id', lambda p: (p[0], p[1]), lambda w: (w[0], w[1])),
        ('rot90', lambda p: (Lval - p[1], p[0]), lambda w: (-w[1], w[0])),
        ('rot180', lambda p: (Lval - p[0], Lval - p[1]), lambda w: (-w[0], -w[1])),
        ('rot270', lambda p: (p[1], Lval - p[0]), lambda w: (w[1], -w[0])),
        ('reflx', lambda p: (Lval - p[0], p[1]), lambda w: (-w[0], w[1])),
        ('refly', lambda p: (p[0], Lval - p[1]), lambda w: (w[0], -w[1])),
        ('diag', lambda p: (p[1], p[0]), lambda w: (w[1], w[0])),
        ('antidiag', lambda p: (Lval - p[1], Lval - p[0]), lambda w: (-w[1], -w[0])),
    ]


def transform(sq, pmap, lmap):
    out = []
    for x, y, c, s in sq:
        a = pmap((x, y))
        w = lmap((c, s))
        out.append((a[0], a[1], w[0], w[1]))
    return out


def quarter_relabel(sq):
    """Same squares, frame columns relabelled: (c,s) -> (-s,c), i.e. u' = v."""
    return [(x, y, -s, c) for x, y, c, s in sq]


def to_json(sq, Lval, note):
    return {'L': str(Lval), 'note': note,
            'squares': [{'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)}
                        for x, y, c, s in sq]}


def all_fixtures():
    """List of (name, squares, expected) with expected = ('PASS',) or (reason, index)."""
    base = base_squares()
    fixtures = []
    variants = [('', base), ('relabel_', quarter_relabel(base))]
    for vname, sq0 in variants:
        for gname, pmap, lmap in symmetries(L):
            sq = transform(sq0, pmap, lmap)
            fixtures.append((vname + 'base_' + gname, sq, ('PASS',)))
            for pname, psq, exp in perturbations(sq0):
                fixtures.append((vname + pname + '_' + gname, transform(psq, pmap, lmap), exp))
    return fixtures


def check_fixture(name, sq, exp, log):
    """Certify the expected outcome of one fixture exactly. Returns True/False."""
    ok = True
    if len(sq) != 17:
        log.append('%s: not 17 squares' % name); return False
    for x, y, c, s in sq:
        if c*c + s*s != 1:
            log.append('%s: non-unit rotation' % name); return False
    r = certify(sq, L)
    if exp == ('PASS',):
        if r['wall_bad'] or r['sep_fail']:
            log.append('%s: expected PASS but walls %s / unseparated %s'
                       % (name, r['wall_bad'][:2], r['sep_fail'][:2]))
            ok = False
        if r['min_wall_margin'] != 0:
            log.append('%s: minimum wall margin %s, expected 0' % (name, r['min_wall_margin']))
            ok = False
    elif exp[0] == 'wall violation':
        bad_sq = sorted(set(k for k, _ in r['wall_bad']))
        if bad_sq != [exp[1]]:
            log.append('%s: wall-violating squares %s, expected [%d]' % (name, bad_sq, exp[1]))
            ok = False
    else:
        i, j = exp[1]
        if r['wall_bad']:
            log.append('%s: unexpected wall violation %s' % (name, r['wall_bad'][:2])); ok = False
        if r['sep_fail'] != [(i, j)]:
            log.append('%s: unseparated pairs %s, expected [(%d,%d)]' % (name, r['sep_fail'], i, j))
            ok = False
        if not any(o[0] == i and o[1] == j for o in r['overlaps']):
            log.append('%s: no exact common interior point for (%d,%d)' % (name, i, j)); ok = False
    return ok


def check_contacts(log):
    """Exact contact certificates on the base packing, incl. which owner's axes separate."""
    sq = base_squares()
    ok = True
    for i, j, z, kind, owner in CONTACTS:
        gi, gj = pair_gaps(sq[i], sq[j])
        if max(gi + gj) != 0:
            log.append('contact (%d,%d): max gap %s, expected exactly 0' % (i, j, max(gi + gj)))
            ok = False
        if z is None:        # edge-edge: both endpoints of the shared segment and its midpoint
            a2, u, v = frame(sq[i])
            pts = [(a2[0] + u[0]/2 + t*v[0], a2[1] + u[1]/2 + t*v[1])
                   for t in (F(-1, 2), F(-3, 8), F(-1, 4))]
        else:
            pts = [z]
        for p in pts:
            if not (in_closed(sq[i], p) and in_closed(sq[j], p)):
                log.append('contact (%d,%d): point %s not in both closed squares' % (i, j, p))
                ok = False
        sep_i = max(gi) >= 0
        sep_j = max(gj) >= 0
        if owner == 'i':
            want = sep_i
        elif owner == 'both':
            want = sep_i and sep_j
        elif owner == 'j-only':
            want = sep_j and not sep_i
        else:                                   # 'i-only'
            want = sep_i and not sep_j
        if not want:
            log.append('contact (%d,%d): owner pattern %s fails (gaps i %s, j %s)'
                       % (i, j, owner, [str(g) for g in gi], [str(g) for g in gj]))
            ok = False
    for k, z, wall in WALL_CONTACTS:
        if z not in vertices(sq[k]):
            log.append('wall contact %d %s: %s is not a vertex' % (k, wall, z)); ok = False
        coord = z[0] if wall.startswith('x') else z[1]
        target = F(0) if wall.endswith('0') else L
        if coord != target:
            log.append('wall contact %d %s: coordinate %s' % (k, wall, coord)); ok = False
    return ok


def run_all():
    log = []
    ok = check_contacts(log)
    fx = all_fixtures()
    n_ok = 0
    for name, sq, exp in fx:
        if check_fixture(name, sq, exp, log):
            n_ok += 1
        else:
            ok = False
    return ok, fx, n_ok, log


def main(argv):
    ok, fx, n_ok, log = run_all()
    base = base_squares()
    r = certify(base, L)
    print('rotated exact-contact fixtures: %d/%d certified' % (n_ok, len(fx)))
    print('base packing: L=6, wall-zero vertices=%d, unseparated pairs=%d'
          % (len(r['wall_zero']), len(r['sep_fail'])))
    for i, j, z, kind, owner in CONTACTS:
        gi, gj = pair_gaps(base[i], base[j])
        print('  contact (%2d,%2d) %-58s gaps_i=[%s] gaps_j=[%s]'
              % (i, j, kind, ', '.join('%.3g' % float(g) for g in gi),
                 ', '.join('%.3g' % float(g) for g in gj)))
    for line in log[:20]:
        print('  FAIL:', line)
    if '--write' in argv:
        d = argv[argv.index('--write') + 1]
        os.makedirs(d, exist_ok=True)
        for name, sq, exp in fx:
            with open(os.path.join(d, name + '.json'), 'w') as fh:
                json.dump(to_json(sq, L, 'rotated exact-contact fixture; expected %s' % (exp,)), fh)
        print('wrote %d fixtures to %s' % (len(fx), d))
    print('CERTIFICATES OK' if ok else 'CERTIFICATES FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
