"""er6_lib.py -- independent exact geometry kernel for the ER6 audit (Team B, er6-audit).

Written from scratch by the non-author auditor; it does NOT import or copy the
master's centre_capacity.py / replay_capacity.py / robust_erosion.py.
Python 3 standard library only; all certificate arithmetic is fractions.Fraction.
Every check raises AuditError explicitly (no assert-only certificates).

Conventions
-----------
* A closed convex polygon is a list of vertices (x, y) (Fractions).
* An OPEN forbidden region is given as ('open', halfplanes, vertices) where
  halfplanes is a list of (nx, ny, h) meaning the open region is
  { z : nx*zx + ny*zy < h for every row }.  vertices are those of its closure.
* Forbidden-centre region for an axis-parallel b-square and a closed convex
  obstacle O is int(O + [-b/2,b/2]^2).  Here O + P is computed as the convex
  hull of all vertex sums (NOT from the support-function formula (8) of the
  master's text; formula (8) is checked against it separately).
"""
from fractions import Fraction as F

class AuditError(Exception):
    pass

def need(cond, msg):
    if not cond:
        raise AuditError(msg)

# ---------------------------------------------------------------- basic geometry
def cross(o, a, b):
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])

def hull(points):
    """Exact convex hull, counter-clockwise, collinear points removed.
    Degenerate inputs return 1 point or 2 segment endpoints."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    h = lower[:-1] + upper[:-1]
    if len(h) == 0:
        return pts[:1]
    return h

def area2(poly):
    """Twice the signed area."""
    s = F(0)
    n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i+1) % n]
        s += a[0]*b[1] - a[1]*b[0]
    return s

def square_vertices(x, y, c, t, side):
    """Closed square of given side, centre (x,y), edge frame u=(c,t), v=(-t,c)."""
    hs = F(side)/2
    return [(x + hs*(i*c - j*t), y + hs*(i*t + j*c)) for (i, j) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def axis_square(x, y, side):
    hs = F(side)/2
    return [(x+hs, y+hs), (x-hs, y+hs), (x-hs, y-hs), (x+hs, y-hs)]

def minkowski(P, Q):
    return hull([(p[0]+q[0], p[1]+q[1]) for p in P for q in Q])

def halfplanes_of(poly):
    """Outward half-planes (nx, ny, h) of a CCW convex polygon with >= 3 vertices."""
    need(len(poly) >= 3 and area2(poly) > 0, 'halfplanes_of: need a CCW polygon with positive area')
    rows = []
    n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i+1) % n]
        nx, ny = b[1]-a[1], -(b[0]-a[0])        # outward for CCW
        rows.append((nx, ny, nx*a[0] + ny*a[1]))
    return rows

def open_region(poly):
    return ('open', halfplanes_of(poly), list(poly))

def forbidden_centres(obstacle_vertices, b):
    """int(O + [-b/2,b/2]^2) as an open region."""
    return open_region(minkowski(hull(obstacle_vertices), axis_square(F(0), F(0), b)))

def in_open(region, z):
    return all(nx*z[0] + ny*z[1] < h for (nx, ny, h) in region[1])

def sat_interiors_disjoint(P, Q):
    """Separating-axis test for two closed convex polygons (>=3 vertices each):
    interiors are disjoint iff for some edge normal of P or Q the projections
    satisfy max <= min (touching allowed)."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            a = poly[i]; b = poly[(i+1) % n]
            nx, ny = b[1]-a[1], -(b[0]-a[0])
            if nx == 0 and ny == 0:
                continue
            pp = [nx*v[0] + ny*v[1] for v in P]
            qq = [nx*v[0] + ny*v[1] for v in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return True
    return False

# ---------------------------------------------------------------- method S: height sweep
def slice_open(region, y):
    """Open horizontal slice (lo, hi) of an open convex region at height y, or None."""
    lo = None; hi = None
    for (nx, ny, h) in region[1]:
        if nx == 0:
            if not (ny*y < h):
                return None
        elif nx > 0:
            v = (h - ny*y)/nx
            hi = v if hi is None or v < hi else hi
        else:
            v = (h - ny*y)/nx
            lo = v if lo is None or v > lo else lo
    need(lo is not None and hi is not None, 'unbounded forbidden region')
    if lo < hi:
        return (lo, hi)
    return None

def uncovered_point(x0, x1, intervals):
    """Return a point of the closed segment [x0,x1] not in the union of the
    given open intervals, or None if the union covers [x0,x1]."""
    cur = x0
    while True:
        reach = None
        for (lo, hi) in intervals:
            if lo < cur < hi and (reach is None or hi > reach):
                reach = hi
        if reach is None:
            return cur
        if reach > x1:
            return None
        cur = reach

def free_x_at(y, x0, x1, regions):
    slices = []
    for r in regions:
        s = slice_open(r, y)
        if s is not None:
            slices.append(s)
    return uncovered_point(x0, x1, slices)

def line_rows(region):
    return [(nx, ny, h) for (nx, ny, h) in region[1]]

def sweep_projection(x0, x1, y0, y1, regions, return_witness=False):
    """Exact closed y-projection of E ∩ ([x0,x1] x R) where
    E = [x0,x1] x [y0,y1] minus the union of the open regions.
    Critical heights: y0, y1 and the heights of ALL pairwise intersections of the
    lines carrying region edges and the two strip lines x=x0, x=x1 (superset of
    every height at which the order of slice endpoints can change).
    Returns merged list of closed intervals (lo, hi), lo <= hi."""
    if x0 > x1 or y0 > y1:
        return ([], {}) if return_witness else []
    rel = []
    for r in regions:
        xs = [v[0] for v in r[2]]; ys = [v[1] for v in r[2]]
        if min(xs) < x1 and max(xs) > x0 and min(ys) < y1 and max(ys) > y0:
            rel.append(r)
    rows = [row for r in rel for row in r[1]] + [(F(1), F(0), x0), (F(1), F(0), x1)]
    crit = {y0, y1}
    for i in range(len(rows)):
        a1, b1, c1 = rows[i]
        for j in range(i+1, len(rows)):
            a2, b2, c2 = rows[j]
            det = a1*b2 - a2*b1
            if det != 0:
                y = (a1*c2 - a2*c1)/det
                if y0 < y < y1:
                    crit.add(y)
    ys = sorted(crit)
    pt_ok = {}
    wit = {}
    for y in ys:
        w = free_x_at(y, x0, x1, rel)
        pt_ok[y] = w is not None
        if w is not None:
            wit[y] = w
    cells = []
    for a, b in zip(ys, ys[1:]):
        m = (a+b)/2
        w = free_x_at(m, x0, x1, rel)
        if w is not None:
            need(pt_ok[a] and pt_ok[b], 'sweep: open cell allowed but an endpoint is not (closedness violated)')
            cells.append((a, b))
            wit[m] = w
    parts = [(y, y) for y in ys if pt_ok[y]] + cells
    merged = merge_closed(parts)
    return (merged, wit) if return_witness else merged

def merge_closed(parts):
    out = []
    for lo, hi in sorted(parts):
        need(lo <= hi, 'bad interval')
        if out and lo <= out[-1][1]:
            if hi > out[-1][1]:
                out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out

# ---------------------------------------------------------------- method C: clipping
def clip_closed(poly, nx, ny, h):
    """poly ∩ {nx*x+ny*y >= h} for a (possibly degenerate) convex polygon given by
    its vertex list.  Kept vertices plus all crossing points of vertex PAIRS
    (not only edges), then hull.  Returns [] if empty."""
    vals = [nx*p[0] + ny*p[1] - h for p in poly]
    keep = [p for p, v in zip(poly, vals) if v >= 0]
    if not keep:
        return []
    if len(keep) == len(poly):
        return list(poly)
    extra = []
    n = len(poly)
    for i in range(n):
        for j in range(i+1, n):
            vi, vj = vals[i], vals[j]
            if (vi < 0 < vj) or (vj < 0 < vi):
                r = vi/(vi - vj)
                a = poly[i]; b = poly[j]
                extra.append((a[0] + r*(b[0]-a[0]), a[1] + r*(b[1]-a[1])))
    return hull(keep + extra)

def clip_projection(x0, x1, y0, y1, regions, keep_degenerate=True, closed_forbidden=False):
    """E ∩ strip as a union of closed convex pieces: subtract each open region R
    by P \\ R = union over rows of P ∩ {n·z >= h}.  Projection = union of the
    y-ranges of the pieces.  keep_degenerate=False drops zero-area pieces
    (a deliberately UNSAFE mutation).  closed_forbidden=True subtracts the
    CLOSED region instead (P ∩ {n·z > h}, approximated by keeping only pieces
    with positive area not lying on the boundary) -- also an UNSAFE mutation,
    implemented in method S instead; here unused."""
    need(not closed_forbidden, 'use sweep for closed mutation')
    if x0 > x1 or y0 > y1:
        return [], 0
    pieces = [hull([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])]
    for r in regions:
        xs = [v[0] for v in r[2]]; ys = [v[1] for v in r[2]]
        if not (min(xs) < x1 and max(xs) > x0 and min(ys) < y1 and max(ys) > y0):
            continue
        new = {}
        for p in pieces:
            px = [v[0] for v in p]; py = [v[1] for v in p]
            if max(px) <= min(xs) or min(px) >= max(xs) or max(py) <= min(ys) or min(py) >= max(ys):
                new[tuple(sorted(p))] = p     # cannot meet the open region
                continue
            for (nx, ny, h) in r[1]:
                q = clip_closed(p, nx, ny, h)
                if q:
                    new[tuple(sorted(q))] = q
        pieces = list(new.values())
    ivals = []
    for p in pieces:
        if not keep_degenerate and (len(p) < 3 or area2(p) == 0):
            continue
        ys_ = [v[1] for v in p]
        ivals.append((min(ys_), max(ys_)))
    return merge_closed(ivals), len(pieces)

# ---------------------------------------------------------------- 1-D packing number
def greedy_points(ivals, b):
    pts = []
    for lo, hi in sorted(ivals):
        z = lo if not pts else max(lo, pts[-1] + b)
        while z <= hi:
            pts.append(z)
            z = z + b
    return pts

def nu_bruteforce_check(ivals, b, pts):
    """Independent optimality certificate for the greedy count k=len(pts):
    for every j, the greedy j-th point g_j is the least possible j-th point.
    We certify k+1 points are impossible by showing that the least feasible
    (k+1)-th point exceeds max(Y): i.e. after g_k the set Y ∩ [g_k + b, inf) is
    empty.  Together with the exchange lemma (proved in the audit text) this
    shows nu_b = k."""
    if not pts:
        need(not ivals, 'greedy empty but Y nonempty')
        return True
    last = pts[-1] + b
    for lo, hi in ivals:
        need(hi < last, 'greedy not maximal: point available after last greedy point')
    for i in range(1, len(pts)):
        need(pts[i] - pts[i-1] >= b, 'greedy points not b-separated')
    for p in pts:
        need(any(lo <= p <= hi for lo, hi in ivals), 'greedy point outside Y')
    return True

# ---------------------------------------------------------------- line (TI) capacity
def chord(poly, x):
    """Closed vertical chord [ylo, yhi] of a closed convex polygon at abscissa x, or None."""
    ys = []
    n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i+1) % n]
        if a[0] == x:
            ys.append(a[1])
        if (a[0] - x)*(b[0] - x) < 0:
            ys.append(a[1] + (x - a[0])*(b[1]-a[1])/(b[0]-a[0]))
    if not ys:
        return None
    return (min(ys), max(ys))

def int_floor_affine(gp, gq, p, q, b):
    """Exact integral over [p,q] of floor(g(x)/b), g affine with g(p)=gp, g(q)=gq."""
    need(q > p, 'empty integration interval')
    need(gp >= 0 and gq >= 0, 'negative gap: obstacles overlap or wrong order')
    lo_m = min(gp, gq)/b; hi_m = max(gp, gq)/b
    cuts = {p, q}
    if gp != gq:
        m = lo_m.numerator // lo_m.denominator + 1
        while m < hi_m:
            # x with g(x) = m*b
            cuts.add(p + (m*b - gp)*(q - p)/(gq - gp))
            m += 1
    cuts = sorted(cuts)
    tot = F(0)
    for a, c in zip(cuts, cuts[1:]):
        gm = gp + (gq - gp)*((a+c)/2 - p)/(q - p)
        v = gm/b
        tot += (v.numerator // v.denominator)*(c - a)
    return tot

def line_capacity(obstacles, L, b):
    """(1/b) * integral_0^L sum over free vertical intervals J of floor(|J|/b) dx,
    obstacles = closed convex polygons (their interiors are removed)."""
    xs = {F(0), F(L)}
    for P in obstacles:
        for v in P:
            if 0 < v[0] < L:
                xs.add(v[0])
    xs = sorted(xs)
    total = F(0)
    for p, q in zip(xs, xs[1:]):
        m = (p+q)/2
        act = []
        for P in obstacles:
            px = [v[0] for v in P]
            if min(px) < m < max(px):
                cp = chord(P, p); cq = chord(P, q); cm = chord(P, m)
                need(cp is not None and cq is not None and cm is not None, 'chord missing')
                # linearity check at the midpoint (chord ends are affine on [p,q])
                need(cm[0]*2 == cp[0]+cq[0] and cm[1]*2 == cp[1]+cq[1], 'chord not affine on piece')
                act.append((cm[0], cp, cq))
        act.sort()
        prev_p, prev_q = F(0), F(0)
        for (_, cp, cq) in act:
            total += int_floor_affine(cp[0]-prev_p, cq[0]-prev_q, p, q, b)
            prev_p, prev_q = cp[1], cq[1]
        total += int_floor_affine(F(L)-prev_p, F(L)-prev_q, p, q, b)
    return total/b
