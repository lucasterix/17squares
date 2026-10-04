"""Exact (fractions.Fraction) geometry for the coupled-incidence relaxation R_perp.

Every decision in this module uses exact rational arithmetic. No floats are used
in any predicate. A square is given by (x, y, c, s) with rational centre (x, y)
and rational (c, s) with c^2 + s^2 = 1 exactly (Pythagorean rotation), i.e.
Q = (x, y) + R_theta [-1/2, 1/2]^2 with cos(theta) = c, sin(theta) = s.

Conventions (see COUPLED.tex):
  * interior chords: length of (line) cap int(Q); zero on supporting lines;
  * lines in direction class n (integer normal vector): {p : <p, n> = t};
    all chord lengths are measured by the extent of <p, d>, d = (-n_y, n_x),
    i.e. true length times |n| -- the same factor for chords and sections,
    so comparisons are exact and scale-free;
  * octagon core O(Q) = Q cap sigma(Q), sigma = reflection in the horizontal
    line through the centre (sigma(Q) is the square of tilt -theta).
"""
from fractions import Fraction as F

HALF = F(1, 2)


def check_unit(c, s):
    assert c * c + s * s == 1, "rotation must be exactly orthogonal"


def square_vertices(q):
    x, y, c, s = q
    out = []
    for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
        out.append((x + c * u - s * v, y + s * u + c * v))
    return out  # counter-clockwise


def square_normals(q):
    _, _, c, s = q
    return [(c, s), (-s, c)]


def octagon_normals(q):
    _, _, c, s = q
    return [(c, s), (-s, c), (c, -s), (s, c)]


def dot(p, n):
    return p[0] * n[0] + p[1] * n[1]


def clip(poly, n, off):
    """Keep {p : <p, n> <= off} of a convex polygon (Sutherland-Hodgman, exact)."""
    out = []
    m = len(poly)
    for i in range(m):
        P = poly[i]
        Q = poly[(i + 1) % m]
        dp = dot(P, n) - off
        dq = dot(Q, n) - off
        if dp <= 0:
            out.append(P)
        if (dp < 0 < dq) or (dq < 0 < dp):
            t = dp / (dp - dq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def octagon(q):
    """O(Q) = Q cap Q_{-theta} (same centre): clip Q by the two mirrored slabs."""
    x, y, c, s = q
    poly = square_vertices(q)
    for n in ((c, -s), (s, c)):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            off = dot((x, y), nn) + HALF
            poly = clip(poly, nn, off)
    return poly


def proj(poly, n):
    vals = [dot(p, n) for p in poly]
    return min(vals), max(vals)


def separating_axis(P, Q, axes):
    """Return an axis n with max_P <n> <= min_Q <n> or max_Q <= min_P, else None.
    Existence of such an axis proves int(P) and int(Q) are disjoint."""
    for n in axes:
        a0, a1 = proj(P, n)
        b0, b1 = proj(Q, n)
        if a1 <= b0 or b1 <= a0:
            return n
    return None


def strictly_inside_square(p, q):
    x, y, c, s = q
    d = (p[0] - x, p[1] - y)
    return abs(dot(d, (c, s))) < HALF and abs(dot(d, (-s, c))) < HALF


def common_interior_point(q1, q2):
    """Exact point in int(Q1) cap int(Q2), or None if the clipped intersection
    has no interior (then the caller must not claim overlap)."""
    poly = square_vertices(q1)
    x, y, c, s = q2
    for n in ((c, s), (-s, c)):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            poly = clip(poly, nn, dot((x, y), nn) + HALF)
            if not poly:
                return None
    if len(poly) < 3:
        return None
    k = len(poly)
    p = (sum(v[0] for v in poly) / k, sum(v[1] for v in poly) / k)
    if strictly_inside_square(p, q1) and strictly_inside_square(p, q2):
        return p
    return None


def chord_extent(poly, n, t):
    """Extent of <p, d> over poly cap {<p, n> = t}, d = (-n_y, n_x). For t strictly
    inside the support of a convex polygon (never at a vertex projection in our use)
    this equals |d| times the interior chord length."""
    d = (-n[1], n[0])
    pts = []
    m = len(poly)
    for i in range(m):
        P = poly[i]
        Q = poly[(i + 1) % m]
        dp = dot(P, n) - t
        dq = dot(Q, n) - t
        if dp == 0:
            pts.append(P)
        if (dp < 0 < dq) or (dq < 0 < dp):
            r = dp / (dp - dq)
            pts.append((P[0] + r * (Q[0] - P[0]), P[1] + r * (Q[1] - P[1])))
    if len(pts) < 2:
        return F(0)
    vs = [dot(p, d) for p in pts]
    return max(vs) - min(vs)


DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]  # horizontal, vertical, two diagonal line families


def line_budget_check(squares, L, directions=DIRECTIONS):
    """Exact check of: for every line {<p,n>=t} with n in `directions`,
    sum_i chord(int Q_i) <= chord(int [0,L]^2).
    Method: G(t) = sum chords - section is affine between consecutive breakpoints
    (vertex projections of all squares and of the container); we evaluate G exactly
    at two interior points of each open interval and extrapolate to both one-sided
    limits. Values at breakpoints are <= the one-sided limits (supporting lines carry
    zero interior chord; interior points of a support are continuity points).
    Returns (ok, worst_value, where)."""
    polys = [square_vertices(q) for q in squares]
    box = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    worst = None
    where = None
    for n in directions:
        bps = sorted(set(dot(p, n) for P in polys + [box] for p in P))
        for k in range(len(bps) - 1):
            a, b = bps[k], bps[k + 1]
            t1 = a + (b - a) / 3
            t2 = a + 2 * (b - a) / 3
            g1 = sum(chord_extent(P, n, t1) for P in polys) - chord_extent(box, n, t1)
            g2 = sum(chord_extent(P, n, t2) for P in polys) - chord_extent(box, n, t2)
            ga = 2 * g1 - g2  # limit at a from the right
            gb = 2 * g2 - g1  # limit at b from the left
            for val, at in ((ga, (n, a, '+')), (gb, (n, b, '-'))):
                if worst is None or val > worst:
                    worst, where = val, at
    return (worst <= 0), worst, where


def containment_check(squares, L):
    worst = None
    for (x, y, c, s) in squares:
        w = abs(c) + abs(s)
        for z in (x, y):
            v = max(w / 2 - z, z - (L - w / 2))
            if worst is None or v > worst:
                worst = v
    return worst <= 0, worst


def octagon_disjointness_check(squares):
    """Every pair of octagon cores has a separating axis among their edge normals."""
    octs = [octagon(q) for q in squares]
    bad = []
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            axes = octagon_normals(squares[i]) + octagon_normals(squares[j])
            if separating_axis(octs[i], octs[j], axes) is None:
                bad.append((i, j))
    return (not bad), bad


def mirrored(q):
    x, y, c, s = q
    return (x, y, c, -s)


def sign_assignment_analysis(squares, tilted):
    """For every sign assignment of the tilted squares (square i replaced by its
    mirror image in the horizontal line through its centre when sign = 1),
    find an overlapping pair with an exact common interior point.
    Returns (all_fail, n_assignments, table) where all_fail means no assignment
    is an admissible packing (each has a certified common interior point)."""
    n = len(squares)
    idx = {i: k for k, i in enumerate(tilted)}
    # overlap[(i,j)][(si,sj)] = point or None
    ov = {}
    for i in range(n):
        for j in range(i + 1, n):
            tab = {}
            for si in ((0, 1) if i in idx else (0,)):
                for sj in ((0, 1) if j in idx else (0,)):
                    qi = mirrored(squares[i]) if si else squares[i]
                    qj = mirrored(squares[j]) if sj else squares[j]
                    tab[(si, sj)] = common_interior_point(qi, qj)
            ov[(i, j)] = tab
    m = len(tilted)
    all_fail = True
    first_ok = None
    for mask in range(1 << m):
        sg = [0] * n
        for k, i in enumerate(tilted):
            sg[i] = (mask >> k) & 1
        found = None
        for (i, j), tab in ov.items():
            p = tab[(sg[i] if i in idx else 0, sg[j] if j in idx else 0)]
            if p is not None:
                found = (i, j, p)
                break
        if found is None:
            all_fail = False
            first_ok = mask
            break
    return all_fail, (1 << m), first_ok, ov


def chord_interval(poly, n, t):
    """(min, max) of <p, d> over poly cap {<p,n> = t} (d = (-n_y, n_x)), or None if the
    intersection has fewer than two distinct points.  Only used at t strictly between
    breakpoints, where the intersection with a convex polygon is a nondegenerate segment
    or empty."""
    d = (-n[1], n[0])
    pts = []
    m = len(poly)
    for i in range(m):
        P = poly[i]
        Q = poly[(i + 1) % m]
        dp = dot(P, n) - t
        dq = dot(Q, n) - t
        if (dp < 0 < dq) or (dq < 0 < dp):
            r = dp / (dp - dq)
            pts.append((P[0] + r * (Q[0] - P[0]), P[1] + r * (Q[1] - P[1])))
    if len(pts) < 2:
        return None
    vs = [dot(p, d) for p in pts]
    lo, hi = min(vs), max(vs)
    if lo == hi:
        return None
    return lo, hi


def _anchored_slacks(squares, polys, octs, box, n, t):
    """Slacks of the anchored-placement conditions on the line {<p,n>=t}.
    Items = squares whose octagon interior meets the line; anchor = closure of the octagon
    chord; length = interior chord of the square.  Returns (order_key, list_of_slacks)."""
    sec = chord_interval(box, n, t)
    if sec is None:
        return None, []
    s0, s1 = sec
    items = []
    for i in range(len(squares)):
        a = chord_interval(octs[i], n, t)
        if a is None:
            continue
        c = chord_interval(polys[i], n, t)
        items.append((a[0], a[1], c[1] - c[0], i))
    items.sort()
    order = tuple(it[3] for it in items)
    m = len(items)
    pref = [F(0)]
    for it in items:
        pref.append(pref[-1] + it[2])
    sl = []
    for k in range(m):
        sl.append((items[k][0] - s0) - pref[k])            # items before k fit left of anchor k
        sl.append((s1 - items[k][1]) - (pref[m] - pref[k + 1]))  # items after k fit right of anchor k
        sl.append(items[k][2] - (items[k][1] - items[k][0]))     # chord >= anchor length
        for j in range(k + 1, m):
            sl.append((items[j][0] - items[k][1]) - (pref[j] - pref[k + 1]))  # between anchors k, j
    sl.append((s1 - s0) - pref[m])
    return order, sl


def anchored_check(squares, L, directions=DIRECTIONS):
    """Exact check of (R4): on every line {<p,n>=t}, n in `directions`, the squares whose
    octagon interior meets the line admit pairwise disjoint intervals inside the section,
    of their interior chord lengths, each containing its octagon chord (the strongest
    anchoring by certified points).  Conditions are affine in t between breakpoints
    (vertex projections of squares, octagons and the container); they are evaluated at two
    interior points of each interval and extrapolated to both one-sided limits.
    Returns (ok, worst_slack, where)."""
    polys = [square_vertices(q) for q in squares]
    octs = [octagon(q) for q in squares]
    box = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    worst = None
    where = None
    for n in directions:
        bps = sorted(set(dot(p, n) for P in polys + octs + [box] for p in P))
        for k in range(len(bps) - 1):
            a, b = bps[k], bps[k + 1]
            t1 = a + (b - a) / 3
            t2 = a + 2 * (b - a) / 3
            o1, s1 = _anchored_slacks(squares, polys, octs, box, n, t1)
            o2, s2 = _anchored_slacks(squares, polys, octs, box, n, t2)
            assert o1 == o2 and len(s1) == len(s2), 'combinatorics changed inside an interval'
            for g1, g2 in zip(s1, s2):
                for val, at in ((2 * g1 - g2, (n, a, '+')), (2 * g2 - g1, (n, b, '-'))):
                    if worst is None or val < worst:
                        worst, where = val, at
    return (worst is None or worst >= 0), worst, where
