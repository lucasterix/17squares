"""fd_exact.py -- exact checker for free-disk ladder instances FD_m(w) (Team B worker fd2, run 20260924-05).
Own code, Python 3.12 standard library only, exact Fractions, explicit raises (no assert statements).
Never run with python -O (nothing depends on assert, but the project rule stands).

Objects.  A closed unit square Q = c + R_theta [-1/2,1/2]^2 is given by a rational centre and a rational
rotation (cos, sin) with cos^2 + sin^2 = 1 exactly; the usual input is t = tan(theta/2) (rational), giving
cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2).  Its width (axis-parallel bounding-box side) is |cos| + |sin|.
A disk is OPEN, with rational centre p and rational radius r.

Configuration validity (all checks exact, non-strict where contact is allowed):
  V1 every square lies in [0,L]^2  <=>  |x_c - L/2| + width/2 <= L/2 (and same in y)  (bounding box);
  V2 interiors of two squares are disjoint  <=>  some edge normal of one of them weakly separates them
     (separating-axis theorem for convex polygons: closed polygons with disjoint interiors have a
     separating line; for two squares one can take it parallel to an edge);
  V3 the open disk lies in [0,L]^2  <=>  p in [r, L-r]^2;
  V4 the open disk misses int(Q)  <=>  dist(p, Q) >= r  (Q is the closure of its interior)  <=>
     dist(p,Q)^2 >= r^2, where dist(p,Q)^2 = max(|u|-1/2,0)^2 + max(|v|-1/2,0)^2 in the square's frame.
FD_m(w) witness: V1-V4 hold, exactly 16 squares and one disk of radius >= 1/2, L <= V = 11689/2500, and at
least 16-m squares have width <= w.  Such a witness is a RELAXATION WITNESS (16 squares + a disk), not a
packing of 17 squares.  The smallest w for which a configuration is an FD_m(w) witness is its (16-m)-th
smallest width ('largest narrow width'): it refutes FD_m(w') exactly for all w' >= that width.

usage (repository root; D = teams/team-b/runs/20260924-05/fd2):
  python D/fd_exact.py controls            -> runs C-E1V, C-GDEF-ENDPOINT-01, C-witnesses, C-mutation
                                             expected last line: FD2 EXACT CONTROLS PASS
  python D/fd_exact.py check <cfg.json> [m] [w]
                                          -> validity + FD_m(w) verdict for an fd2-format configuration
"""
import json
import os
import sys
from fractions import Fraction as F

HALF = F(1, 2)
QUARTER = F(1, 4)
V = F(11689, 2500)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))


class CheckError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CheckError(msg)


# ------------------------------------------------------------------ geometry
def cs_of_t(t):
    t = F(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def width_of_t(t):
    c, s = cs_of_t(t)
    return abs(c) + abs(s)


def narrow_tan_ok(t, w):
    """|t| <= t_w := (1 - sqrt(2 - w^2))/(1 + w) for 1 <= w < sqrt2, decided exactly: width_of_t is strictly
    increasing in |t| on [0, tan(pi/8)] (derivative numerator 2 - 4|t| - 2t^2 > 0 there) and tan(pi/8) =
    sqrt2 - 1 > 41/100, so for |t| <= 41/100 one has |t| <= t_w  <=>  width_of_t(t) <= w."""
    t, w = F(t), F(w)
    return abs(t) <= F(41, 100) and width_of_t(t) <= w


def sq(x, y, c=F(1), s=F(0)):
    return (F(x), F(y), F(c), F(s))


def sq_t(x, y, t):
    c, s = cs_of_t(t)
    return (F(x), F(y), c, s)


def width(q):
    return abs(q[2]) + abs(q[3])


def frame(q):
    return (q[2], q[3]), (-q[3], q[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def half_extent(q, n):
    u, v = frame(q)
    return (abs(dot(u, n)) + abs(dot(v, n))) / 2


def sat_gap(a, b):
    """max over the 4 edge normals of (|d.n| - h_a(n) - h_b(n)); |n| = 1 exactly.
    >= 0  <=>  interiors disjoint (weak separation)."""
    d = (b[0] - a[0], b[1] - a[1])
    best = None
    for n in list(frame(a)) + list(frame(b)):
        g = abs(dot(d, n)) - half_extent(a, n) - half_extent(b, n)
        best = g if best is None or g > best else best
    return best


def point_square_dist2(p, q):
    x, y, c, s = q
    rx, ry = p[0] - x, p[1] - y
    du = max(abs(rx * c + ry * s) - HALF, F(0))
    dv = max(abs(-rx * s + ry * c) - HALF, F(0))
    return du * du + dv * dv


def check_valid(L, squares, disks):
    """V1-V4; disks = list of (px, py, r).  Raises CheckError; returns diagnostics."""
    L = F(L)
    need(L > 0, 'L must be positive')
    for i, q in enumerate(squares):
        need(q[2] * q[2] + q[3] * q[3] == 1, 'square %d: cos^2+sin^2 != 1' % i)
        w = width(q)
        need(q[0] - w / 2 >= 0 and q[0] + w / 2 <= L, 'square %d not inside in x' % i)
        need(q[1] - w / 2 >= 0 and q[1] + w / 2 <= L, 'square %d not inside in y' % i)
    gmin = None
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            g = sat_gap(squares[i], squares[j])
            need(g >= 0, 'squares %d and %d overlap (SAT gap %s)' % (i, j, float(g)))
            gmin = g if gmin is None or g < gmin else gmin
    dmin = None
    for k, (px, py, r) in enumerate(disks):
        need(r > 0, 'disk %d radius must be positive' % k)
        need(r <= px <= L - r and r <= py <= L - r, 'disk %d not inside [0,L]^2' % k)
        for i, q in enumerate(squares):
            d2 = point_square_dist2((px, py), q)
            need(d2 >= r * r, 'disk %d meets the interior of square %d' % (k, i))
            dmin = d2 if dmin is None or d2 < dmin else dmin
    for k in range(len(disks)):
        for m in range(k + 1, len(disks)):
            dx, dy = disks[k][0] - disks[m][0], disks[k][1] - disks[m][1]
            need(dx * dx + dy * dy >= (disks[k][2] + disks[m][2]) ** 2, 'disks %d and %d overlap' % (k, m))
    return {'L': L, 'min_sat_gap': gmin, 'min_disk_square_dist2': dmin}


def fd_verdict(L, squares, disks, m, w):
    """Exact FD_m(w) witness test.  Returns (is_witness, info).  Validity is checked first (raises)."""
    L, w = F(L), F(w)
    info = check_valid(L, squares, disks)
    reasons = []
    if len(squares) != 16:
        reasons.append('not 16 squares (%d)' % len(squares))
    if len(disks) != 1:
        reasons.append('not exactly one disk (%d)' % len(disks))
    elif disks[0][2] < HALF:
        reasons.append('disk radius %s < 1/2' % disks[0][2])
    if L > V:
        reasons.append('L > V')
    widths = sorted(width(q) for q in squares)
    n_narrow = sum(1 for x in widths if x <= w)
    if n_narrow < 16 - m:
        reasons.append('narrow count %d < 16-m = %d at w = %s' % (n_narrow, 16 - m, w))
    info['n_narrow_at_w'] = n_narrow
    if len(squares) == 16 and 16 - m >= 1:
        info['largest_narrow_width'] = widths[16 - m - 1]
    return (not reasons), dict(info, reasons=reasons)


# ------------------------------------------------------------------ io
def load_cfg(path):
    d = json.load(open(path, encoding='utf-8'))
    L = F(d['L'])
    squares = []
    for e in d['squares']:
        if 't' in e:
            squares.append(sq_t(e['x'], e['y'], F(e['t'])))
        elif 'tau' in e:
            squares.append(sq_t(e['x'], e['y'], F(e['tau'])))
        else:
            squares.append(sq(e['x'], e['y'], F(e.get('cos', 1)), F(e.get('sin', 0))))
    disks = []
    for e in d.get('disks', []):
        disks.append((F(e['x']), F(e['y']), F(e.get('r', '1/2'))))
    if 'disk' in d:
        e = d['disk']
        disks.append((F(e['x']), F(e['y']), F(e.get('r', '1/2'))))
    return L, squares, disks, d


def expect_fail(fn, *args, contains=None):
    try:
        fn(*args)
    except CheckError as e:
        if contains is not None:
            need(contains in str(e), 'unexpected error: %s' % e)
        return str(e)
    raise CheckError('mutation accepted: %s' % (args,))


# ------------------------------------------------------------------ controls
def control_e1v():
    L, squares, disks, _ = load_cfg(os.path.join(HERE, 'inputs', 'e1v.json'))
    need(L == V, 'E1V is not at L = V')
    need(len(squares) == 17 and not disks, 'E1V shape')
    info = check_valid(L, squares, [])
    tilted = [i for i, q in enumerate(squares) if q[3] != 0]
    axis = [i for i, q in enumerate(squares) if q[3] == 0 and q[2] == 1]
    need(len(tilted) == 7 and len(axis) == 10, 'E1V: expected 7 tilted and 10 axis squares')
    print('  E1V: exact 17-square packing at L = V (min SAT gap %.3e), 10 axis + 7 tilted squares'
          % float(info['min_sat_gap']))
    out = []
    for k in tilted:
        rest = [q for i, q in enumerate(squares) if i != k]
        disk = (squares[k][0], squares[k][1], HALF)
        for w in (F(21, 20), F(127, 125), F(5479, 5000)):
            ok6, inf6 = fd_verdict(L, rest, [disk], 6, w)
            need(ok6, 'E1V minus square %d rejected as FD_6(%s) witness: %s' % (k, w, inf6['reasons']))
            need(inf6['n_narrow_at_w'] == 10, 'narrow count')
            need(inf6['largest_narrow_width'] == 1, 'largest narrow width should be 1 (axis squares)')
            ok5, inf5 = fd_verdict(L, rest, [disk], 5, w)
            need(not ok5, 'E1V minus square %d ACCEPTED as FD_5 witness (count check broken)' % k)
            need(any('narrow count 10 < 16-m = 11' in r for r in inf5['reasons']), 'FD_5 rejection reason')
        out.append((k, float(inf6['min_disk_square_dist2'])))
    print('  C-E1V: E1V minus each of its 7 tilted squares (indices %s) + that square\'s inscribed disk is an '
          'exact FD_6(w) witness at L = V for w in {21/20, 127/125, 5479/5000} (narrow count 10) and is '
          'rejected as FD_5 (narrow count 10 < 11)' % tilted)
    return out


def control_gdef_endpoint():
    """GDEF-ENDPOINT-01: t > 0, c = cos t, s = sin t, w = c + s, ell(w) = w - 2cs.  At v = ell(w)/2 the open
    horizontal chord of the tilted square has length exactly 1.  Exact instance tan(t/2) = 1/100."""
    h = F(1, 100)
    c, s = cs_of_t(h)
    need(c == F(9999, 10001) and s == F(200, 10001), 'c, s')
    w = c + s
    need(w == F(10199, 10001) and w < F(21, 20), 'w')
    ell = w - 2 * c * s
    need(ell == 1 + w - w * w, 'ell identity ell = 1 + w - w^2')
    v = ell / 2
    need(v == F(98000599, 200040002), 'v value %s' % v)
    need(v - (c - s) / 2 == s * (1 - c) and s * (1 - c) > 0, 'v beyond the flat part')
    chord = (w / 2 - v) / (c * s)
    need(chord == 1, 'chord at v = ell/2 is not exactly 1')
    # geometry: axis squares A = [0,1]^2, B = [2,3]x[0,1]; tilted Z whose lowest vertex is (1+s^2, 1-cs):
    # its chord at y = 1 is exactly [1,2] (length 1), i.e. y = 1 lies at offset v = ell/2 below its centre.
    A = sq(HALF, HALF)
    B = sq(F(5, 2), HALF)
    zx = 1 + s * s + (c - s) / 2
    zy = 1 - c * s + w / 2
    need(zy - 1 == v, 'Z centre offset')
    Z = (zx, zy, c, s)
    L = F(4)
    info = check_valid(L, [A, B, Z], [])
    need(info['min_sat_gap'] == 0, 'boundary control must be an exact contact (gap 0)')
    # the contact points are the corners (1,1) and (2,1): both on Z's boundary, not in its interior
    for p in ((F(1), F(1)), (F(2), F(1))):
        rx, ry = p[0] - zx, p[1] - zy
        u, vv = rx * c + ry * s, -rx * s + ry * c
        need(max(abs(u), abs(vv)) == HALF, 'contact corner not on the boundary of Z')
    eps = F(1, 10 ** 9)
    expect_fail(check_valid, L, [A, sq(F(5, 2) - eps, HALF), Z], [], contains='overlap')
    expect_fail(check_valid, L, [sq(HALF + eps, HALF), B, Z], [], contains='overlap')
    expect_fail(check_valid, L, [A, B, (zx, zy - eps, c, s)], [], contains='overlap')
    # strict-endpoint wording check: at |v| = ell/2 the chord is 1, so 'chord >= 1 iff |v| < ell/2' is false;
    # the correct statement for t > 0 is 'chord >= 1 iff |v| <= ell/2' (chord > 1 iff |v| < ell/2).
    v2 = v + eps
    need((w / 2 - v2) / (c * s) < 1, 'chord beyond the endpoint should be < 1')
    print('  C-GDEF-ENDPOINT-01: tan(t/2) = 1/100, v = ell(w)/2 = 98000599/200040002, v-(c-s)/2 = s(1-c) > 0, '
          'open chord exactly 1; the window-of-width-1 contact configuration is accepted with SAT gap 0 and '
          'rejected after any 1e-9 narrowing/lowering')


def control_witnesses():
    base = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'h16w', 'controls')
    names = ['witness_A_15sq_2disks_L467_100.json', 'witness_B_15sq_2disks_L467_100.json',
             'witness_C_14sq_3disks_L23_5.json']
    for nm in names:
        L, squares, disks, _ = load_cfg(os.path.join(base, nm))
        info = check_valid(L, squares, disks)
        need(L < V, 'witness L')
        ok, inf = fd_verdict(L, squares, disks[:1], 2, F(21, 20))
        need(not ok and any('not 16 squares' in r for r in inf['reasons']), nm + ' should not be an FD_2 witness')
        print('  C-witnesses: %s valid (%d squares + %d disks at L = %s); not an FD instance (%s)'
              % (nm, len(squares), len(disks), L, inf['reasons'][0]))


def control_mutations():
    eps = F(1, 10 ** 9)
    a = sq(HALF, HALF)
    expect_fail(check_valid, 4, [a, sq(F(3, 2) - eps, HALF)], [], contains='overlap')
    check_valid(4, [a, sq(F(3, 2), HALF)], [])
    expect_fail(check_valid, 4, [a], [(F(3, 2) - eps, HALF, HALF)], contains='meets')
    check_valid(4, [a], [(F(3, 2), HALF, HALF)])
    expect_fail(check_valid, 4, [a], [(F(3, 2), HALF - eps, HALF)], contains='not inside')
    expect_fail(check_valid, 4, [sq(HALF - eps, HALF)], [], contains='not inside')
    # corner distance: disk touching a square corner exactly
    r = HALF
    check_valid(4, [a], [(1 + F(3, 10), 1 + F(2, 5), r)])        # (0.3,0.4) -> dist 1/2 exactly
    expect_fail(check_valid, 4, [a], [(1 + F(3, 10) - eps, 1 + F(2, 5), r)], contains='meets')
    # narrow count / width checks: build 16 axis squares in a grid with a free disk by construction at L=5
    grid = [sq(HALF + i + (1 if i >= 2 else 0), HALF + j + (1 if j >= 2 else 0)) for i in range(4) for j in range(4)]
    disk = [(F(5, 2), F(5, 2), HALF)]
    ok, inf = fd_verdict(5, grid, disk, 0, 1)
    need(not ok and 'L > V' in inf['reasons'], 'L > V not detected')
    # width above w by a rational epsilon
    tb = F(1, 50)
    wq = width_of_t(tb)
    g2 = list(grid)
    g2[0] = sq_t(HALF + 1, HALF + 1, tb)     # placed anywhere; validity irrelevant for the count test
    widths = sorted(width(q) for q in g2)
    need(sum(1 for x in widths if x <= wq - eps) == 15, 'width count below')
    need(sum(1 for x in widths if x <= wq) == 16, 'width count at')
    # L = V + 1e-9 must be rejected as an FD witness even if valid (cross grid, disk of radius 1/4)
    for L, bad in ((V + eps, True), (V, False)):
        g = L - 4
        cross = [sq(HALF + i + (g if i >= 2 else 0), HALF + j + (g if j >= 2 else 0)) for i in range(4) for j in range(4)]
        ok, inf = fd_verdict(L, cross, [(L / 2, L / 2, F(1, 4))], 0, 1)
        need(not ok and (('L > V' in inf['reasons']) == bad), 'L > V test at L = %s' % L)
    print('  C-mutation: overlap 1e-9, disk intrusion 1e-9 (edge and corner), containment 1e-9, L > V, width '
          'threshold at a rational epsilon: all rejected; exact contacts accepted')


def main(argv):
    if len(argv) >= 2 and argv[1] == 'controls':
        control_e1v()
        control_gdef_endpoint()
        control_witnesses()
        control_mutations()
        print('FD2 EXACT CONTROLS PASS')
        return 0
    if len(argv) >= 3 and argv[1] == 'check':
        L, squares, disks, d = load_cfg(argv[2])
        m = int(argv[3]) if len(argv) >= 4 else int(d.get('m', 2))
        w = F(argv[4]) if len(argv) >= 5 else F(d.get('w', '21/20'))
        ok, inf = fd_verdict(L, squares, disks, m, w)
        print('VALID configuration: L = %s (%.9f), %d squares, %d disk(s); min SAT gap %.3e; min disk-square '
              'dist^2 %s' % (L, float(L), len(squares), len(disks), float(inf['min_sat_gap']),
                             None if inf['min_disk_square_dist2'] is None else '%.9f' % float(inf['min_disk_square_dist2'])))
        if 'largest_narrow_width' in inf:
            print('narrow count at w = %s: %d; largest narrow width (the (16-m)-th smallest width) = %.9f'
                  % (w, inf['n_narrow_at_w'], float(inf['largest_narrow_width'])))
        print(('FD_%d(%s) WITNESS (relaxation witness: 16 squares + a disk, not a packing)' % (m, w)) if ok
              else ('NOT an FD_%d(%s) witness: %s' % (m, w, '; '.join(inf['reasons']))))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except CheckError as e:
        print('CHECK FAILED: %s' % e)
        sys.exit(1)
