"""Exact checker for H16 configurations and m = 1 packings (stdlib, Fraction only). VERSION 2.

Version 2 (2026-09-23) of h16_exact.py at producer commit 370fcae (Team A note N1, applied
to the selftest, the only part of h16_exact.py that used assert): identical logic, except that
every `assert` is replaced by an explicit check `if not (...): raise CertificateError(...)`.
The selftest PASS line carries "(v2)"; a failed check prints "H16 EXACT FAIL (v2): ..." and
the exit status is 1.  Mechanical equivalence with v1: tests/check_v2_equivalence.py.

Written from scratch for worker h16 (no import from other workers).

Objects
  square: centre (x, y), rotation (cos, sin) with cos^2 + sin^2 = 1 exactly;
          closed unit square {C + (a u + b v)/2 : |a|, |b| <= 1}, u = (c, s), v = (-s, c).
  disk:   centre (a, b), radius 1/2 (open disk).
Checks (all exact, no tolerance):
  containment      every vertex of every square in [0, L]^2; disk centre in [1/2, L-1/2]^2
  disjointness     separating-axis test on the four edge normals u_i, v_i, u_j, v_j
                   (weak separation: touching allowed, interiors disjoint)
  width            w = |c| + |s|;  narrow: w <= W = 2289/2000;  wide: w > W
  disk clearance   squared distance from the disk centre to each closed square >= 1/4
                   (open disk of radius 1/2 disjoint from the open square interior
                   <=> distance from centre to the closed square >= 1/2)

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/h16_exact_v2.py selftest
  python teams/team-b/runs/20260923-01/h16/h16_exact_v2.py disk <file.json>      # 16 narrow + disk
  python teams/team-b/runs/20260923-01/h16/h16_exact_v2.py packing <file.json>   # 17 squares, report m
Expected last line of selftest: H16 EXACT SELFTEST PASS (v2)
"""
import json
import sys
import itertools
from fractions import Fraction as F


class CertificateError(Exception):
    """raised by every explicit check (v2: replaces assert; python -O cannot skip it)"""

V = F(11689, 2500)
W = F(2289, 2000)
QUARTER = F(1, 4)
HALF = F(1, 2)


def rat(v):
    if isinstance(v, int):
        return F(v)
    if isinstance(v, str) and all(ch in '0123456789-/ ' for ch in v):
        return F(v)
    raise ValueError('non-rational input value: %r' % (v,))


class Square:
    __slots__ = ('x', 'y', 'c', 's', 'w')

    def __init__(self, x, y, c, s):
        self.x, self.y, self.c, self.s = x, y, c, s
        if c * c + s * s != 1:
            raise ValueError('cos^2 + sin^2 != 1')
        self.w = abs(c) + abs(s)

    def vertices(self):
        c, s = self.c, self.s
        out = []
        for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            out.append((self.x + (a * c - b * s) / 2, self.y + (a * s + b * c) / 2))
        return out

    def normals(self):
        return ((self.c, self.s), (-self.s, self.c))


def from_tau(tau, x, y):
    """rotation with half-angle tangent tau: c = (1-t^2)/(1+t^2), s = 2t/(1+t^2)"""
    tau = F(tau)
    d = 1 + tau * tau
    return Square(F(x), F(y), (1 - tau * tau) / d, 2 * tau / d)


def contained(q, L):
    return all(0 <= vx <= L and 0 <= vy <= L for vx, vy in q.vertices())


def separated(p, q):
    """True iff interiors are disjoint (weak separation on one of 4 axes); returns axis index or None"""
    Pv, Qv = p.vertices(), q.vertices()
    for k, (nx, ny) in enumerate(p.normals() + q.normals()):
        a = [nx * vx + ny * vy for vx, vy in Pv]
        b = [nx * vx + ny * vy for vx, vy in Qv]
        if min(b) >= max(a) or min(a) >= max(b):
            return k
    return None


def dist2_point_square(px, py, q):
    rx, ry = px - q.x, py - q.y
    u = rx * q.c + ry * q.s
    v = -rx * q.s + ry * q.c
    du = max(abs(u) - HALF, F(0))
    dv = max(abs(v) - HALF, F(0))
    return du * du + dv * dv


def check_disk_config(L, squares, disk, require_narrow=True):
    """returns dict of exact results; ok True iff a valid 16+disk configuration"""
    res = {'L': str(L), 'n_squares': len(squares)}
    res['contained'] = all(contained(q, L) for q in squares)
    a, b = disk
    res['disk_in_container'] = (HALF <= a <= L - HALF) and (HALF <= b <= L - HALF)
    bad = [(i, j) for i, j in itertools.combinations(range(len(squares)), 2)
           if separated(squares[i], squares[j]) is None]
    res['overlapping_pairs'] = bad
    res['widths_narrow'] = all(q.w <= W for q in squares)
    res['max_width'] = str(max(q.w for q in squares))
    d2 = [dist2_point_square(a, b, q) for q in squares]
    res['min_disk_dist2'] = str(min(d2))
    res['disk_clear'] = all(t >= QUARTER for t in d2)
    res['ok'] = (res['contained'] and res['disk_in_container'] and not bad and res['disk_clear']
                 and (res['widths_narrow'] or not require_narrow) and len(squares) == 16)
    return res


def check_packing(L, squares):
    res = {'L': str(L), 'n_squares': len(squares)}
    res['contained'] = all(contained(q, L) for q in squares)
    bad = [(i, j) for i, j in itertools.combinations(range(len(squares)), 2)
           if separated(squares[i], squares[j]) is None]
    res['overlapping_pairs'] = bad
    res['m_wide'] = sum(1 for q in squares if q.w > W)
    res['ok'] = res['contained'] and not bad and len(squares) == 17
    return res


def load(path):
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    L = rat(d['L'])
    sq = []
    for e in d['squares']:
        if 'tau' in e:
            sq.append(from_tau(rat(e['tau']), rat(e['x']), rat(e['y'])))
        else:
            sq.append(Square(rat(e['x']), rat(e['y']), rat(e['cos']), rat(e['sin'])))
    disk = None
    if 'disk' in d:
        disk = (rat(d['disk']['x']), rat(d['disk']['y']))
        if 'r' in d['disk'] and rat(d['disk']['r']) != HALF:
            raise ValueError('disk radius must be 1/2')
    return L, sq, disk


def cross_squares(g):
    """sixteen axis squares in four 2x2 corner blocks of [0, 4+g]^2"""
    out = []
    for bx in (0, 1):
        for by in (0, 1):
            ox = F(0) if bx == 0 else 2 + g
            oy = F(0) if by == 0 else 2 + g
            for i in (0, 1):
                for j in (0, 1):
                    out.append(Square(ox + i + HALF, oy + j + HALF, F(1), F(0)))
    return out


def selftest():
    # 1. cross at L = 4 + 985/1393 (> 4 + 1/sqrt2): valid 16 + disk and valid m = 1 packing
    g = F(985, 1393)
    if not (2 * g * g > 1):  # g > 1/sqrt2
        raise CertificateError('check failed: 2 * g * g > 1')
    L = 4 + g
    sq = cross_squares(g)
    r = check_disk_config(L, sq, (L / 2, L / 2))
    if not (r['ok']):
        raise CertificateError(r)
    if not (L > V):
        raise CertificateError('check failed: L > V')
    p = check_packing(L, sq + [from_tau(F(12, 29), L / 2, L / 2)])
    if not (p['ok'] and p['m_wide'] == 1):
        raise CertificateError(p)
    # 2. cross with g = 7/10 < 1/sqrt2: disk must fail clearance (2 g^2 < 1)
    g2 = F(7, 10)
    if not (2 * g2 * g2 < 1):
        raise CertificateError('check failed: 2 * g2 * g2 < 1')
    r2 = check_disk_config(4 + g2, cross_squares(g2), ((4 + g2) / 2, (4 + g2) / 2))
    if not (not r2['disk_clear'] and r2['contained'] and not r2['overlapping_pairs']):
        raise CertificateError(r2)
    # 3. overlap detection: two axis squares at distance 99/100
    a = Square(F(1, 2), F(1, 2), F(1), F(0))
    b = Square(F(149, 100), F(1, 2), F(1), F(0))
    if not (separated(a, b) is None):
        raise CertificateError('check failed: separated(a, b) is None')
    b2 = Square(F(3, 2), F(1, 2), F(1), F(0))
    if not (separated(a, b2) is not None):
        raise CertificateError('check failed: separated(a, b2) is not None')
    # 4. tilted narrow width check: tau = 1/13 -> width = (1-t^2+2t)/(1+t^2)
    q = from_tau(F(1, 13), 1, 1)
    if not (q.w == F(168 + 26, 170) and q.w <= W):
        raise CertificateError('check failed: q.w == F(168 + 26, 170) and q.w <= W')
    q2 = from_tau(F(1, 12), 1, 1)
    if not (q2.w > W):  # tan(tW/2) ~ 0.07888 lies between 1/13 and 1/12
        raise CertificateError('check failed: q2.w > W')
    # 5. E1V (exact rational packing at V, m = 7) passes the packing check; no 16-subset is narrow
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    e1v = os.path.join(here, '..', '..', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
    if os.path.exists(e1v):
        Le, se, _ = load(e1v)
        pe = check_packing(Le, se)
        if not (pe['ok'] and pe['m_wide'] == 7 and Le == V):
            raise CertificateError(pe)
        print('E1V control: packing at L = V, m = 7 -> outside every narrow-16 domain')
    else:
        print('E1V control file not found (skipped)')
    print('cross: 16+disk valid at L = 4 + 985/1393 =', float(L), '; m=1 packing valid')
    print('H16 EXACT SELFTEST PASS (v2)')


def main(argv):
    if len(argv) < 2 or argv[1] == 'selftest':
        selftest()
        return 0
    mode, path = argv[1], argv[2]
    L, sq, disk = load(path)
    if mode == 'disk':
        r = check_disk_config(L, sq, disk)
        r['L_le_V'] = L <= V
        print(json.dumps(r, indent=1))
        print('H16 COUNTEREXAMPLE VERIFIED' if (r['ok'] and L <= V) else
              ('VALID 16+DISK CONFIGURATION (L > V)' if r['ok'] else 'INVALID CONFIGURATION'))
        return 0 if r['ok'] else 1
    if mode == 'packing':
        r = check_packing(L, sq)
        print(json.dumps(r, indent=1))
        print('VALID PACKING' if r['ok'] else 'INVALID PACKING')
        return 0 if r['ok'] else 1
    raise SystemExit('unknown mode')


if __name__ == '__main__':
    try:
        rc = main(sys.argv)
    except CertificateError as exc:
        print('H16 EXACT FAIL (v2): %s' % (exc,))
        sys.exit(1)
    sys.exit(rc)
