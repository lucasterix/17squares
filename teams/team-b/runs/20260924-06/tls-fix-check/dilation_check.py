"""tls-fix-check item 3 (non-author, independent code): admissibility of the
wall-centred dilation positive control of TLS_v2.tex (Section 9, item 6).

Input (read-only): teams/team-b/runs/20260924-05/tls/inputs/e1v.json (byte-identical
to ec6d3f2).  The seven squares with sin != 0 are E1V's tilted cluster.
Map:  x -> L + r (x - L),  y -> ybar + r (y - ybar),  ybar = mean centre height of the
seven, orientations unchanged, r in {10001/10000, 1001/1000}.  Also the identity and
the withdrawn centroid dilation (x -> xbar + r (x - xbar)).

Exact checks (fractions.Fraction only; no import of producer code):
  * cos^2 + sin^2 == 1 exactly for each square (true unit squares);
  * containment: all four vertices in [0,L]^2 (convex, so the square is inside);
  * disjoint interiors, two independent methods:
      (M1) separating axis over the 4 edge normals of the pair (weak separation);
      (M2) exact Sutherland-Hodgman clipping of one square by the other; the
           intersection polygon must have zero area.
    M1 and M2 must agree on every pair.
Replay: python teams/team-b/runs/20260924-06/tls-fix-check/dilation_check.py
Expected last line: DILATION CHECK PASS
"""
import json, os, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
INP = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'tls', 'inputs', 'e1v.json')


def verts(cx, cy, c, s):
    # u = (c, s), u' = (-s, c); vertices = centre + (eps1 u + eps2 u')/2, in cyclic order
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((cx + (e1 * c - e2 * s) / 2, cy + (e1 * s + e2 * c) / 2))
    return out


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def area2(P):
    n = len(P)
    return sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))


def ccw(P):
    return P if area2(P) > 0 else P[::-1]


def sat_separated(P, Q):
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            nx, ny = b[1] - a[1], a[0] - b[0]
            pp = [nx * x + ny * y for x, y in P]
            qq = [nx * x + ny * y for x, y in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return True
    return False


def clip(subject, clipper):
    out = list(subject)
    m = len(clipper)
    for i in range(m):
        a, b = clipper[i], clipper[(i + 1) % m]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            dp, dq = cross(a, b, p), cross(a, b, q)
            if dp >= 0:
                out.append(p)
            if (dp >= 0) != (dq >= 0) and dp != dq:
                t = dp / (dp - dq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def admissible(sq, L):
    V = [ccw(verts(*q)) for q in sq]
    minmarg = None
    for i, P in enumerate(V):
        for x, y in P:
            m = min(x, y, L - x, L - y)
            if minmarg is None or m < minmarg[0]:
                minmarg = (m, i)
    contain = all(0 <= x <= L and 0 <= y <= L for P in V for x, y in P)
    bad = []
    for i in range(len(V)):
        for j in range(i + 1, len(V)):
            m1 = sat_separated(V[i], V[j])
            I = clip(V[i], V[j])
            m2 = (len(I) < 3) or area2(I) == 0
            if m1 != m2:
                raise RuntimeError('method disagreement on pair %d,%d' % (i, j))
            if not m1:
                bad.append((i, j))
    return contain, bad, minmarg


def selftest():
    """both overlap detectors must flag a genuine overlap and accept a pure edge contact."""
    c, s = F(3, 5), F(4, 5)
    A = ccw(verts(F(2), F(2), c, s))
    B = ccw(verts(F(2) + F(1, 3), F(2), c, s))              # overlaps A
    C = ccw(verts(F(2) + c, F(2) + s, c, s))                # shares a full edge with A
    Dd = ccw(verts(F(2) + F(1), F(2) + F(1), F(1), F(0)))   # axis square touching nothing / vertex
    for P, Q, sep in ((A, B, False), (A, C, True)):
        m1 = sat_separated(P, Q)
        I = clip(P, Q)
        m2 = (len(I) < 3) or area2(I) == 0
        if m1 != sep or m2 != sep:
            raise RuntimeError('selftest failed')
    if not (sat_separated(A, Dd) == ((len(clip(A, Dd)) < 3) or area2(clip(A, Dd)) == 0)):
        raise RuntimeError('selftest disagreement')
    print('selftest: overlap detected, edge contact accepted, methods agree')


def main():
    selftest()
    D = json.load(open(INP, encoding='utf-8'))
    L = F(D['L'])
    if L != F(11689, 2500):
        raise RuntimeError('unexpected L')
    idx, sq = [], []
    for i, q in enumerate(D['squares']):
        c, s = F(q['cos']), F(q['sin'])
        if c * c + s * s != 1:
            raise RuntimeError('square %d is not a unit square exactly' % i)
        if s != 0:
            idx.append(i)
            sq.append((F(q['x']), F(q['y']), c, s))
    if len(sq) != 7:
        raise RuntimeError('expected 7 tilted squares, got %d' % len(sq))
    # full 17-square E1V admissibility as a sanity baseline for my checker
    full = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in D['squares']]
    c17, b17, m17 = admissible(full, L)
    print('E1V 17 squares: contained=%s overlapping_pairs=%s min_margin=%.4e' % (c17, b17, float(m17[0])))
    if not c17 or b17:
        raise RuntimeError('baseline E1V not admissible under my checker')
    xb = sum(q[0] for q in sq) / 7
    yb = sum(q[1] for q in sq) / 7
    print('tilted indices', idx, ' xbar~%.6f ybar~%.6f' % (float(xb), float(yb)))
    res = {}
    for kind in ('identity', 'wall', 'centroid'):
        for r in ((F(1),) if kind == 'identity' else (F(10001, 10000), F(1001, 1000))):
            cx0 = L if kind == 'wall' else xb
            S = [(cx0 + r * (x - cx0), yb + r * (y - yb), c, s) for x, y, c, s in sq]
            contain, bad, mm = admissible(S, L)
            ok = contain and not bad
            key = '%s r=%s' % (kind, r)
            res[key] = {'contained': contain, 'overlapping_pairs': bad,
                        'min_vertex_wall_margin_float': float(mm[0]),
                        'argmin_square_index_in_e1v': idx[mm[1]], 'admissible': ok}
            print('%-22s contained=%-5s overlaps=%s admissible=%-5s min margin %.4e (square %d)' % (
                key, contain, bad, ok, float(mm[0]), idx[mm[1]]))
    need = {'identity r=1': True, 'wall r=10001/10000': True, 'wall r=1001/1000': True,
            'centroid r=10001/10000': False, 'centroid r=1001/1000': False}
    for k, v in need.items():
        if res[k]['admissible'] != v:
            raise RuntimeError('unexpected admissibility for ' + k)
    with open(os.path.join(HERE, 'dilation_check_result.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    print('DILATION CHECK PASS')


if __name__ == '__main__':
    main()
