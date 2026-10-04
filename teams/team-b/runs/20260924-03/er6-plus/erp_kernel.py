"""erp_kernel.py -- exact geometry kernel for ER6PLUS (Team B worker er6-plus).

Written from scratch by er6-plus.  It does NOT import, copy or paraphrase the
master's centre_capacity.py / replay_capacity.py / robust_erosion.py, and it
does not import er6-audit's er6_lib.py (that library is used only in the
separate, attributed cross-check `erp_check.py cross`).

Python 3 standard library only.  All certificate arithmetic uses
fractions.Fraction.  Every check raises CheckError explicitly; nothing relies
on `assert` (so `python -O` could not silently skip a check, although -O must
not be used anyway).

Conventions
-----------
* Points are pairs of Fractions.
* A "row" (nx, ny, h) is the inequality nx*x + ny*y < h (strict) when it
  describes an OPEN forbidden set, and nx*x + ny*y <= h for its closure.
* forbidden_rows(...) returns the 8 rows of the OPEN set of centres w of an
  axis-parallel closed square w + [-b/2,b/2]^2 whose interior meets the
  interior of a closed square of side a, centre z, edge frame u=(c,t),
  v=(-t,c).  Derivation (separating axes / Minkowski sum, see ER6PLUS.tex):
  the interiors meet iff |n.(w-z)| < h_K(n) + h_S(n) for all four axes
  n in {e_x, e_y, u, v}, where h_K, h_S are the half-widths of the two squares
  along n:  h_K(e_x)=h_K(e_y)=(a/2)(|c|+|t|), h_S(e_x)=h_S(e_y)=b/2,
            h_K(u)=h_K(v)=a/2,             h_S(u)=h_S(v)=(b/2)(|c|+|t|).

Primary projection method ("boundary witness", method W)
--------------------------------------------------------
For a closed strip box B=[xl,xr]x[yl,yh] and open convex sets F_1..F_n, the
set Y = proj_y(B minus union F_j) equals proj_y of
    (left edge of B  union  all edges of all closures cl F_j)  cap B  minus union F_j.
Reason: if the slice at height y is nonempty, its least point x* is either xl
or the right end of the open slice of some F_j, and then (x*,y) lies on the
boundary of cl F_j.  Every edge is clipped to B (closed parameter interval)
and the OPEN parameter interval of each F_k is removed; the remaining closed
parameter pieces (points included) are mapped to heights.

Secondary projection method ("height sweep", method H), also written here
------------------------------------------------------------------------
All heights where two of the carrying lines (8 per F_j, plus x=xl, x=xr)
intersect, plus yl, yh, are critical; the slice predicate is evaluated exactly
at every critical height and at the midpoint of every open cell between
consecutive critical heights.  Closedness of the result is verified.
"""
from fractions import Fraction as F


class CheckError(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise CheckError(msg)


# ------------------------------------------------------------------ constants
V = F(11689, 2500)
RHO = F(1, 128)
B_CORE = F(64, 65)


def inner_side(rho):
    return 1 - 8 * rho


# ------------------------------------------------------------------ squares
def square_corners(z, c, t, a):
    """Corners of the closed square of side a, centre z, frame u=(c,t), v=(-t,c)."""
    h = F(a) / 2
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((z[0] + h * (e1 * c - e2 * t), z[1] + h * (e1 * t + e2 * c)))
    return out


def forbidden_rows(z, c, t, a, b):
    """8 strict rows of the open forbidden-centre set for an axis b-square."""
    s = abs(c) + abs(t)
    axes = (
        ((F(1), F(0)), a * s / 2 + b / 2),
        ((F(0), F(1)), a * s / 2 + b / 2),
        ((c, t), a / 2 + b * s / 2),
        ((-t, c), a / 2 + b * s / 2),
    )
    rows = []
    for (nx, ny), H in axes:
        d = nx * z[0] + ny * z[1]
        rows.append((nx, ny, d + H))
        rows.append((-nx, -ny, -d + H))
    return rows


def in_open(rows, w):
    return all(nx * w[0] + ny * w[1] < h for nx, ny, h in rows)


def in_closed(rows, w):
    return all(nx * w[0] + ny * w[1] <= h for nx, ny, h in rows)


def _cross(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def convex_hull(points):
    """Monotone chain, CCW, collinear points removed."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lo = []
    for p in pts:
        while len(lo) >= 2 and _cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and _cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def polygon_from_rows(rows):
    """Vertices (CCW) of the closed polygon {nx x + ny y <= h}, by pairwise
    line intersection and filtering (no reliance on row order)."""
    cand = []
    n = len(rows)
    for i in range(n):
        a1, b1, h1 = rows[i]
        for j in range(i + 1, n):
            a2, b2, h2 = rows[j]
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue
            x = (h1 * b2 - h2 * b1) / det
            y = (a1 * h2 - a2 * h1) / det
            if in_closed(rows, (x, y)):
                cand.append((x, y))
    hull = convex_hull(cand)
    req(len(hull) >= 3, 'polygon_from_rows: degenerate polygon')
    return hull


def octagon(z, c, t, a, b):
    """(rows, closed vertex list) of the forbidden-centre set; the vertex list
    is cross-checked against the hull of the 16 vertex sums (Minkowski sum)."""
    rows = forbidden_rows(z, c, t, a, b)
    poly = polygon_from_rows(rows)
    hb = b / 2
    sums = [(p[0] + sx * hb, p[1] + sy * hb) for p in square_corners(z, c, t, a)
            for sx in (-1, 1) for sy in (-1, 1)]
    mk = convex_hull(sums)
    req(sorted(mk) == sorted(poly), 'octagon: row polygon != Minkowski hull')
    req(len(poly) == 8, 'octagon: expected 8 vertices, got %d' % len(poly))
    # every edge must lie on one of the rows (facet check)
    for k in range(len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]
        req(any(nx * p[0] + ny * p[1] == h and nx * q[0] + ny * q[1] == h
                for nx, ny, h in rows), 'octagon: edge not on a row line')
    return rows, poly


# ------------------------------------------------- SAT via vertex projections
def interiors_disjoint(P, Q):
    """Closed convex polygons (vertex lists, >=3 vertices, nondegenerate).
    Interiors are disjoint iff some edge normal of P or Q weakly separates the
    two vertex projections.  Uses vertex projections only (no half-width
    formula), as an independent predicate."""
    for poly in (P, Q):
        m = len(poly)
        for k in range(m):
            p, q = poly[k], poly[(k + 1) % m]
            nx, ny = q[1] - p[1], p[0] - q[0]
            if nx == 0 and ny == 0:
                continue
            pp = [nx * v[0] + ny * v[1] for v in P]
            qq = [nx * v[0] + ny * v[1] for v in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return True
    return False


def axis_square(w, b):
    h = b / 2
    return [(w[0] + h, w[1] + h), (w[0] - h, w[1] + h), (w[0] - h, w[1] - h), (w[0] + h, w[1] - h)]


# ------------------------------------------------------------ interval tools
def merge_closed(parts):
    out = []
    for lo, hi in sorted(parts):
        req(lo <= hi, 'merge_closed: reversed interval')
        if out and lo <= out[-1][1]:
            if hi > out[-1][1]:
                out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out


def closed_minus_open(s0, s1, opens):
    """[s0,s1] minus union of open intervals (lo,hi) (None = infinite end).
    Returns a list of closed intervals (points allowed)."""
    pieces = [(s0, s1)]
    for lo, hi in opens:
        nxt = []
        for a, c in pieces:
            if lo is not None and a <= lo:
                nxt.append((a, min(c, lo)))
            if hi is not None and c >= hi:
                nxt.append((max(a, hi), c))
        pieces = nxt
    return pieces


def _seg_box(P, Q, xl, xr, yl, yh):
    s0, s1 = F(0), F(1)
    for k, mn, mx in ((0, xl, xr), (1, yl, yh)):
        p = P[k]
        d = Q[k] - P[k]
        if d == 0:
            if p < mn or p > mx:
                return None
        else:
            r1, r2 = (mn - p) / d, (mx - p) / d
            if r1 > r2:
                r1, r2 = r2, r1
            s0, s1 = max(s0, r1), min(s1, r2)
    if s0 > s1:
        return None
    return s0, s1


def _seg_open(P, Q, rows):
    lo = hi = None
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    for nx, ny, h in rows:
        a0 = nx * P[0] + ny * P[1]
        ad = nx * dx + ny * dy
        if ad == 0:
            if not a0 < h:
                return None
        elif ad > 0:
            v = (h - a0) / ad
            hi = v if hi is None else min(hi, v)
        else:
            v = (h - a0) / ad
            lo = v if lo is None else max(lo, v)
    if lo is not None and hi is not None and lo >= hi:
        return None
    return lo, hi


def project_witness(xl, xr, yl, yh, octs, return_points=False):
    """Method W.  octs: list of (rows, vertices).  Returns merged closed
    y-intervals of proj_y(([xl,xr]x[yl,yh]) minus union of open sets), and
    optionally, for each resulting interval endpoint, an explicit witness point."""
    if xl > xr or yl > yh:
        return ([], []) if return_points else []
    segs = [((xl, yl), (xl, yh))]
    for rows, poly in octs:
        m = len(poly)
        for k in range(m):
            segs.append((poly[k], poly[(k + 1) % m]))
    parts = []
    wits = []
    for P, Q in segs:
        box = _seg_box(P, Q, xl, xr, yl, yh)
        if box is None:
            continue
        opens = []
        for rows, _ in octs:
            o = _seg_open(P, Q, rows)
            if o is not None:
                opens.append(o)
        for a, c in closed_minus_open(box[0], box[1], opens):
            pa = (P[0] + a * (Q[0] - P[0]), P[1] + a * (Q[1] - P[1]))
            pc = (P[0] + c * (Q[0] - P[0]), P[1] + c * (Q[1] - P[1]))
            lo, hi = min(pa[1], pc[1]), max(pa[1], pc[1])
            parts.append((lo, hi))
            if return_points:
                wits.append(pa)
                wits.append(pc)
    merged = merge_closed(parts)
    return (merged, wits) if return_points else merged


# ------------------------------------------------------------- method H
def slice_free_point(y, xl, xr, octs):
    """Least x in [xl,xr] with (x,y) outside every open set, or None."""
    ivs = []
    for rows, _ in octs:
        lo = hi = None
        empty = False
        for nx, ny, h in rows:
            r = h - ny * y
            if nx == 0:
                if not r > 0:
                    empty = True
                    break
            elif nx > 0:
                v = r / nx
                hi = v if hi is None else min(hi, v)
            else:
                v = r / nx
                lo = v if lo is None else max(lo, v)
        if empty or (lo is not None and hi is not None and lo >= hi):
            continue
        ivs.append((lo, hi))
    cur = xl
    while cur <= xr:
        best = None
        cov = False
        for lo, hi in ivs:
            if (lo is None or lo < cur) and (hi is None or cur < hi):
                cov = True
                if hi is None:
                    return None
                if best is None or hi > best:
                    best = hi
        if not cov:
            return cur
        cur = best
    return None


def project_sweep(xl, xr, yl, yh, octs):
    """Method H.  Returns merged closed y-intervals (verified closed)."""
    if xl > xr or yl > yh:
        return []
    lines = [(F(1), F(0), xl), (F(1), F(0), xr)]
    for rows, _ in octs:
        lines.extend(rows)
    hs = {yl, yh}
    n = len(lines)
    for i in range(n):
        a1, b1, h1 = lines[i]
        for j in range(i + 1, n):
            a2, b2, h2 = lines[j]
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue
            y = (a1 * h2 - a2 * h1) / det
            if yl <= y <= yh:
                hs.add(y)
    ys = sorted(hs)
    mem = [slice_free_point(y, xl, xr, octs) is not None for y in ys]
    parts = [(y, y) for y, m in zip(ys, mem) if m]
    for k in range(len(ys) - 1):
        mid = (ys[k] + ys[k + 1]) / 2
        if slice_free_point(mid, xl, xr, octs) is not None:
            req(mem[k] and mem[k + 1], 'project_sweep: allowed cell with forbidden end (not closed)')
            parts.append((ys[k], ys[k + 1]))
    return merge_closed(parts)


# ------------------------------------------------------------- 1-D packing
def greedy(Y, b):
    pts = []
    for lo, hi in Y:
        p = lo if not pts else max(lo, pts[-1] + b)
        while p <= hi:
            pts.append(p)
            p = p + b
    return pts


def check_greedy_maximal(Y, b, pts):
    """Certificate for nu_b(Y) = len(pts): pts in Y, b-separated, first point
    = min Y, each next point = least point of Y >= previous + b, and no point
    of Y is >= last + b.  (Exchange argument in ER6PLUS.tex.)"""
    def inY(y):
        return any(lo <= y <= hi for lo, hi in Y)

    def least_geq(t):
        best = None
        for lo, hi in Y:
            if hi >= t:
                cand = max(lo, t)
                if best is None or cand < best:
                    best = cand
        return best
    if not Y:
        req(pts == [], 'greedy: points for empty Y')
        return
    req(pts and pts[0] == min(lo for lo, _ in Y), 'greedy: first point is not min Y')
    for k, p in enumerate(pts):
        req(inY(p), 'greedy: point outside Y')
        if k:
            req(p - pts[k - 1] >= b, 'greedy: separation < b')
            req(p == least_geq(pts[k - 1] + b), 'greedy: not the least admissible point')
    req(least_geq(pts[-1] + b) is None, 'greedy: another point fits')


# ------------------------------------------------------------- strips
def strip_indices(alpha, b, lo, hi):
    """All k with [alpha+kb, alpha+(k+1)b) meeting [lo,hi]."""
    k = 0
    while alpha + k * b > lo:
        k -= 1
    while alpha + (k + 1) * b <= lo:
        k += 1
    out = []
    while alpha + k * b <= hi:
        out.append(k)
        k += 1
    return out


def capacity(octs, alpha, b, L, method='W', xshrink=F(0)):
    """Strip-capacity bound (9) for axis b-squares in [0,L]^2 avoiding the
    open sets.  Returns (total, list of strip records).  xshrink>0 projects
    over the closed sub-strip [x0+xshrink, x1-xshrink] (mutation only)."""
    lo, hi = b / 2, L - b / 2
    recs = []
    total = 0
    for k in strip_indices(alpha, b, lo, hi):
        x0, x1 = alpha + k * b, alpha + (k + 1) * b
        xl, xr = max(x0, lo) + xshrink, min(x1, hi) - xshrink
        if method == 'W':
            Y = project_witness(xl, xr, lo, hi, octs)
        elif method == 'H':
            Y = project_sweep(xl, xr, lo, hi, octs)
        else:
            raise CheckError('unknown method')
        pts = greedy(Y, b)
        check_greedy_maximal(Y, b, pts)
        recs.append({'k': k, 'strip': (x0, x1), 'clip': (xl, xr), 'Y': Y, 'greedy': pts})
        total += len(pts)
    return total, recs


def transpose_octs(octs):
    """Reflect in the diagonal x<->y (for horizontal-strip capacities)."""
    out = []
    for rows, poly in octs:
        r2 = [(ny, nx, h) for nx, ny, h in rows]
        p2 = convex_hull([(p[1], p[0]) for p in poly])
        out.append((r2, p2))
    return out
