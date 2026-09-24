"""Exact checker for configurations of closed unit squares and open disks of radius 1/2
in [0,L]^2 (Team B worker h16w, run 20260923-01; own code, stdlib only, exact Fractions).

A configuration is valid iff
  * every square Q = c + R_theta [-1/2,1/2]^2 lies in [0,L]^2
    (with (cos, sin) rational and cos^2 + sin^2 = 1 exactly),
  * the interiors of any two squares are disjoint (separating-axis test over the four
    edge normals; for convex polygons the interiors are disjoint iff some edge normal
    weakly separates them),
  * every open disk D (centre p, radius 1/2) lies in [0,L]^2, i.e. p in [1/2, L-1/2]^2,
  * every disk is disjoint from every square interior: dist(p, Q)^2 >= 1/4
    (D open, Q the closure of its interior),
  * any two disks are disjoint: |p - q|^2 >= 1.
Every check raises CheckError on failure (no assert statements; safe under python -O,
which must nevertheless not be used).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/h16w_exact.py check <config.json>
  python teams/team-b/runs/20260923-01/h16w/h16w_exact.py witnesses
      -> builds and verifies the exact method-limit witnesses, writes controls/witness_*.json
         expected last line: METHOD-LIMIT WITNESSES VERIFIED
  python teams/team-b/runs/20260923-01/h16w/h16w_exact.py selftest
      -> expected last line: H16W EXACT SELFTEST PASS
"""
import json
import os
import sys
from fractions import Fraction as F

HALF = F(1, 2)
QUARTER = F(1, 4)
V = F(11689, 2500)


class CheckError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CheckError(msg)


def cs_of_tau(t):
    t = F(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def square(x, y, c=F(1), s=F(0)):
    return (F(x), F(y), F(c), F(s))


def width(sq):
    return abs(sq[2]) + abs(sq[3])


def frame(sq):
    _, _, c, s = sq
    return (c, s), (-s, c)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def half_extent(sq, n):
    u, v = frame(sq)
    return (abs(dot(u, n)) + abs(dot(v, n))) / 2


def squares_interiors_disjoint(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    for n in list(frame(a)) + list(frame(b)):
        if abs(dot(d, n)) >= half_extent(a, n) + half_extent(b, n):
            return True
    return False


def point_square_dist2(p, sq):
    x, y, c, s = sq
    rx, ry = p[0] - x, p[1] - y
    du = max(abs(rx * c + ry * s) - HALF, F(0))
    dv = max(abs(-rx * s + ry * c) - HALF, F(0))
    return du * du + dv * dv


def check_config(L, squares, disks, width_caps=None):
    """raise CheckError unless valid; width_caps: optional list of (index, cap, 'le'|'gt')"""
    L = F(L)
    need(L > 0, 'L must be positive')
    for i, sq in enumerate(squares):
        need(sq[2] * sq[2] + sq[3] * sq[3] == 1, 'square %d: cos^2+sin^2 != 1' % i)
        w = width(sq)
        need(sq[0] - w / 2 >= 0 and sq[0] + w / 2 <= L, 'square %d not inside in x' % i)
        need(sq[1] - w / 2 >= 0 and sq[1] + w / 2 <= L, 'square %d not inside in y' % i)
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            need(squares_interiors_disjoint(squares[i], squares[j]),
                 'squares %d and %d overlap' % (i, j))
    for k, p in enumerate(disks):
        need(HALF <= p[0] <= L - HALF and HALF <= p[1] <= L - HALF, 'disk %d not inside' % k)
        for i, sq in enumerate(squares):
            need(point_square_dist2(p, sq) >= QUARTER, 'disk %d meets square %d' % (k, i))
    for k in range(len(disks)):
        for m in range(k + 1, len(disks)):
            dx, dy = disks[k][0] - disks[m][0], disks[k][1] - disks[m][1]
            need(dx * dx + dy * dy >= 1, 'disks %d and %d overlap' % (k, m))
    if width_caps:
        for i, cap, kind in width_caps:
            w = width(squares[i])
            need(w <= cap if kind == 'le' else w > cap, 'square %d violates width condition' % i)
    # diagnostics
    mind = None
    for p in disks:
        for sq in squares:
            d2 = point_square_dist2(p, sq)
            mind = d2 if mind is None or d2 < mind else mind
    return {'L': L, 'n_squares': len(squares), 'n_disks': len(disks), 'min_disk_square_d2': mind}


# ---------------------------------------------------------------- JSON io
def load(path):
    d = json.load(open(path, encoding='utf-8'))
    L = F(d['L'])
    sq = []
    for e in d['squares']:
        if 'tau' in e:
            c, s = cs_of_tau(e['tau'])
        else:
            c, s = F(e.get('cos', 1)), F(e.get('sin', 0))
        sq.append((F(e['x']), F(e['y']), c, s))
    disks = [(F(e['x']), F(e['y'])) for e in d.get('disks', [])]
    if 'disk' in d:
        disks.append((F(d['disk']['x']), F(d['disk']['y'])))
    return L, sq, disks, d


def dump(path, L, squares, disks, note):
    d = {'note': note, 'L': str(L),
         'squares': [{'x': str(q[0]), 'y': str(q[1]), 'cos': str(q[2]), 'sin': str(q[3])} for q in squares],
         'disks': [{'x': str(p[0]), 'y': str(p[1]), 'r': '1/2'} for p in disks]}
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, indent=1) + '\n')


# ---------------------------------------------------------------- method-limit witnesses
def witness_A():
    """15 axis squares + 2 disks at L = 467/100: columns/rows [0,1],[1,2],[2+g,3+g],[3+g,4+g],
    g = 67/100, cell [1,2]^2 removed, disks at (3/2,3/2) and (2+259/1250, 2+259/1250)."""
    g = F(67, 100)
    L = 4 + g
    lows = [F(0), F(1), 2 + g, 3 + g]
    sq = [square(a + HALF, b + HALF) for a in lows for b in lows if not (a == 1 and b == 1)]
    disks = [(F(3, 2), F(3, 2)), (2 + F(259, 1250), 2 + F(259, 1250))]
    return L, sq, disks


def witness_B():
    """15 axis squares + 2 disks at L = 467/100: lower-left corners x in {0,1,2,L-1},
    y in {0,1,2}, plus a top row at x in {0,1,2}, y = L-1; disks at (69/20,69/20), (L-1/2,L-1/2)."""
    L = F(467, 100)
    sq = [square(a + HALF, b + HALF) for a in (F(0), F(1), F(2), L - 1) for b in (F(0), F(1), F(2))]
    sq += [square(a + HALF, L - HALF) for a in (F(0), F(1), F(2))]
    disks = [(F(69, 20), F(69, 20)), (L - HALF, L - HALF)]
    return L, sq, disks


def witness_C():
    """14 axis squares + 3 disks at L = 23/5: rows y in [0,1],[1,2] full (x-cells [0,1]..[3,4]),
    rows y in [2,3] and [L-1,L] without column 4 (x-cells [0,1],[1,2],[2,3]);
    disks at (7/2,5/2), (41/10,33/10), (7/2,41/10)."""
    L = F(23, 5)
    sq = [square(a + HALF, b + HALF) for b in (F(0), F(1)) for a in (F(0), F(1), F(2), F(3))]
    sq += [square(a + HALF, b + HALF) for b in (F(2), L - 1) for a in (F(0), F(1), F(2))]
    disks = [(F(7, 2), F(5, 2)), (F(41, 10), F(33, 10)), (F(7, 2), F(41, 10))]
    return L, sq, disks


def witnesses(outdir):
    res = {}
    for name, fn, nd in (('A_15sq_2disks_L467_100', witness_A, 2),
                         ('B_15sq_2disks_L467_100', witness_B, 2),
                         ('C_14sq_3disks_L23_5', witness_C, 3)):
        L, sq, disks = fn()
        need(len(sq) == 17 - nd, name + ': wrong number of squares')
        need(len(disks) == nd, name + ': wrong number of disks')
        need(L < V, name + ': L not below V')
        r = check_config(L, sq, disks)
        dd = []
        for k in range(len(disks)):
            for m in range(k + 1, len(disks)):
                dx, dy = disks[k][0] - disks[m][0], disks[k][1] - disks[m][1]
                dd.append(dx * dx + dy * dy)
        print('  %s: VALID, L = %s = %.4f < V; %d axis squares + %d disjoint free disks of radius 1/2; '
              'min disk-square dist^2 = %s; disk-disk dist^2 = %s'
              % (name, L, float(L), len(sq), len(disks), r['min_disk_square_d2'], [str(x) for x in dd]))
        if outdir:
            dump(os.path.join(outdir, 'witness_%s.json' % name), L, sq, disks,
                 'EXACT method-limit witness (relaxation, not a packing): %s. Verified by h16w_exact.py.' % fn.__doc__.strip())
        res[name] = (L, sq, disks)
    return res


def selftest():
    # an overlapping pair must be rejected, touching accepted
    a = square(HALF, HALF)
    b = square(F(3, 2), HALF)
    need(squares_interiors_disjoint(a, b), 'touching squares rejected')
    c = square(F(3, 2) - F(1, 10**9), HALF)
    need(not squares_interiors_disjoint(a, c), 'overlap not detected')
    # tilted square touching an axis square at a vertex region
    ct, st = cs_of_tau(F(1, 5))
    t = (F(2), HALF + F(1, 3), ct, st)
    w = width(t)
    t2 = (1 + w / 2, F(2), ct, st)
    need(squares_interiors_disjoint(a, t2), 'separated tilted square rejected')
    # disk tests
    need(point_square_dist2((F(3, 2), HALF), a) == QUARTER, 'disk distance wrong')
    try:
        check_config(F(2), [a], [(F(1), HALF)])
        raise CheckError('disk overlapping square accepted')
    except CheckError as e:
        need('meets' in str(e), 'unexpected error ' + str(e))
    # witness mutation: move disk 2 of witness A by 1/100 towards disk 1 -> must fail
    L, sq, disks = witness_A()
    bad = [disks[0], (disks[1][0] - F(1, 100), disks[1][1] - F(1, 100))]
    try:
        check_config(L, sq, bad)
        raise CheckError('mutated witness accepted')
    except CheckError as e:
        need('overlap' in str(e) or 'meets' in str(e), 'unexpected error ' + str(e))
    print('H16W EXACT SELFTEST PASS')


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    if len(argv) >= 3 and argv[1] == 'check':
        L, sq, disks, _ = load(argv[2])
        r = check_config(L, sq, disks)
        print('VALID CONFIGURATION: L = %s (%.7f), %d squares, %d disks, max width %.6f'
              % (L, float(L), len(sq), len(disks), float(max(width(q) for q in sq))))
        return 0
    if len(argv) >= 2 and argv[1] == 'witnesses':
        out = os.path.join(here, 'controls')
        os.makedirs(out, exist_ok=True)
        witnesses(out)
        print('METHOD-LIMIT WITNESSES VERIFIED')
        return 0
    if len(argv) >= 2 and argv[1] == 'selftest':
        selftest()
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
