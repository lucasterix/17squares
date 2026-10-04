"""adv_geom.py -- exact geometry for the non-author audit of ER6PLUS.

Team B worker er6-plus-adv.  Written from scratch for this audit.  It does NOT
import or copy the producer's erp_kernel.py / erp_check.py, the master's
robust_erosion.py / centre_capacity.py, or er6-audit's er6_lib.py.

Python 3 standard library only; all certificate arithmetic is fractions.Fraction.
Every check raises AuditError explicitly (never rely on assert; never run -O).

Representations
---------------
* point: (x, y) of Fractions.
* convex piece: list of points = output of hull() (CCW polygon with >= 3
  vertices, or a segment [p, q], or a single point [p], or [] = empty).
* open octagon: CCW vertex list P; its open set is {w : cross(P[k], P[k+1], w) > 0
  for all k} (edge forms), its closure uses >= 0.  The octagon is built as the
  convex hull of the 16 vertex sums of K and the axis square B_b (Minkowski sum),
  NOT from the support-function rows; the support-function formula of the
  producer's Lemma 5 is checked against it separately.

Projection methods (both written here)
-------------------------------------
C ("convex pieces"): rect minus the union of open octagons is written exactly as
  a finite union of CLOSED convex pieces: for an open convex polygon O with edge
  forms g_1..g_m (g>0 inside), P \\ O = U_k P n {g_k <= 0} n {g_j >= 0, j<k}.
  The projection is the union of [min, max] of each piece.
S ("slab sweep"): critical heights = all pairwise intersections of carrying lines
  (octagon edges, strip sides) in range plus the range ends; the slice predicate
  is evaluated exactly at every critical height and every cell midpoint.
"""
from fractions import Fraction as Q


class AuditError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise AuditError(msg)


V = Q(11689, 2500)
RHO = Q(1, 128)
BCORE = Q(64, 65)


# ------------------------------------------------------------------ basics
def cross3(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    low = []
    for p in pts:
        while len(low) >= 2 and cross3(low[-2], low[-1], p) <= 0:
            low.pop()
        low.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cross3(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return low[:-1] + up[:-1]


def sq_corners(z, c, t, side):
    """Closed square, centre z, edge normals (c,t), (-t,c); CCW corners."""
    h = Q(side) / 2
    ux, uy = c * h, t * h
    vx, vy = -t * h, c * h
    return [(z[0] + ux + vx, z[1] + uy + vy), (z[0] - ux + vx, z[1] - uy + vy),
            (z[0] - ux - vx, z[1] - uy - vy), (z[0] + ux - vx, z[1] + uy - vy)]


def axis_sq(w, side):
    h = side / 2
    return [(w[0] + h, w[1] + h), (w[0] - h, w[1] + h), (w[0] - h, w[1] - h), (w[0] + h, w[1] - h)]


def edge_forms(P):
    """Affine forms g(w)=A x + B y + C, g>0 strictly inside the CCW polygon P."""
    out = []
    n = len(P)
    need(n >= 3, 'edge_forms: degenerate polygon')
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        A = p[1] - q[1]
        B = q[0] - p[0]
        C = (q[1] - p[1]) * p[0] - (q[0] - p[0]) * p[1]
        out.append((A, B, C))
    return out


def gval(f, w):
    return f[0] * w[0] + f[1] * w[1] + f[2]


def in_open_poly(forms, w):
    return all(gval(f, w) > 0 for f in forms)


def interiors_meet(P, R):
    """Two nondegenerate convex polygons (CCW).  Interiors meet iff along every
    edge normal of P and R the vertex projections overlap in an interval of
    positive length (separating axis theorem for convex polygons)."""
    for poly in (P, R):
        m = len(poly)
        for k in range(m):
            p, q = poly[k], poly[(k + 1) % m]
            nx, ny = q[1] - p[1], p[0] - q[0]
            a = [nx * v[0] + ny * v[1] for v in P]
            b = [nx * v[0] + ny * v[1] for v in R]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True


# ------------------------------------------------------------------ octagons
def octagon(z, c, t, a, b):
    """CCW vertex list of K + B_b (closed), K = square side a centre z frame (c,t)."""
    hb = b / 2
    sums = [(p[0] + sx * hb, p[1] + sy * hb) for p in sq_corners(z, c, t, a)
            for sx in (-1, 1) for sy in (-1, 1)]
    return hull(sums)


def support(P, n):
    return max(n[0] * v[0] + n[1] * v[1] for v in P)


# ------------------------------------------------------------------ method C
def clip_half(piece, f, sgn):
    """piece n {sgn * g >= 0}, exact, degenerate pieces kept."""
    if not piece:
        return []
    vals = [sgn * gval(f, p) for p in piece]
    keep = [p for p, v in zip(piece, vals) if v >= 0]
    n = len(piece)
    if n >= 2:
        for k in range(n):
            p, q = piece[k], piece[(k + 1) % n]
            vp, vq = vals[k], vals[(k + 1) % n]
            if (vp > 0 > vq) or (vp < 0 < vq):
                s = vp / (vp - vq)
                keep.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
    return hull(keep)


def subtract_open(piece, forms):
    """Closed convex piece minus open convex polygon -> list of closed convex pieces."""
    for f in forms:
        if all(gval(f, p) <= 0 for p in piece):
            return [piece]
    out = []
    cur = piece
    for f in forms:
        part = clip_half(cur, f, -1)
        if part:
            out.append(part)
        cur = clip_half(cur, f, +1)
        if not cur:
            break
    return out


def free_pieces(rect, octs):
    """rect=(x0,x1,y0,y1) closed; octs = list of CCW octagon vertex lists (open sets)."""
    x0, x1, y0, y1 = rect
    if x0 > x1 or y0 > y1:
        return []
    pieces = [hull([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])]
    for P in octs:
        forms = edge_forms(P)
        nxt = []
        for pc in pieces:
            nxt.extend(subtract_open(pc, forms))
        pieces = nxt
    return pieces


def merge(ivs):
    out = []
    for lo, hi in sorted(ivs):
        need(lo <= hi, 'merge: reversed interval')
        if out and lo <= out[-1][1]:
            if hi > out[-1][1]:
                out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out


def project_C(rect, octs, axis):
    """axis=1: projection to y; axis=0: projection to x."""
    pcs = free_pieces(rect, octs)
    return merge([(min(p[axis] for p in pc), max(p[axis] for p in pc)) for pc in pcs]), pcs


# ------------------------------------------------------------------ method S
def open_slice(P, y):
    """Open x-interval of int(P) on the horizontal line at height y, or None."""
    ys = [v[1] for v in P]
    if not (min(ys) < y < max(ys)):
        return None
    xs = []
    n = len(P)
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        if p[1] == y:
            xs.append(p[0])
        if (p[1] - y) * (q[1] - y) < 0:
            xs.append(p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
    need(len(xs) >= 2, 'open_slice: fewer than two crossings')
    return (min(xs), max(xs))


def first_free_x(y, xl, xr, octs):
    """Least x in [xl,xr] with (x,y) in no open octagon, or None."""
    ivs = [s for s in (open_slice(P, y) for P in octs) if s is not None]
    cur = xl
    while True:
        best = None
        for lo, hi in ivs:
            if lo < cur < hi and (best is None or hi > best):
                best = hi
        if best is None:
            return cur
        cur = best
        if cur > xr:
            return None


def project_S(xl, xr, yl, yh, octs):
    """Projection to y of ([xl,xr]x[yl,yh]) minus the open octagons."""
    if xl > xr or yl > yh:
        return []
    lines = [(Q(1), Q(0), -xl), (Q(1), Q(0), -xr)]
    for P in octs:
        lines.extend(edge_forms(P))
    hs = {yl, yh}
    for i in range(len(lines)):
        A1, B1, C1 = lines[i]
        for j in range(i + 1, len(lines)):
            A2, B2, C2 = lines[j]
            det = A1 * B2 - A2 * B1
            if det == 0:
                continue
            y = (A2 * C1 - A1 * C2) / det
            if yl <= y <= yh:
                hs.add(y)
    ys = sorted(hs)
    free = [first_free_x(y, xl, xr, octs) is not None for y in ys]
    parts = [(y, y) for y, f in zip(ys, free) if f]
    for k in range(len(ys) - 1):
        mid = (ys[k] + ys[k + 1]) / 2
        if first_free_x(mid, xl, xr, octs) is not None:
            need(free[k] and free[k + 1], 'project_S: open cell free but an end is not (closedness)')
            parts.append((ys[k], ys[k + 1]))
    return merge(parts)


def transpose_poly(P):
    return hull([(v[1], v[0]) for v in P])


# ------------------------------------------------------------------ 1-D packing
def greedy_pts(Y, b):
    pts = []
    for lo, hi in Y:
        p = lo if not pts else max(lo, pts[-1] + b)
        while p <= hi:
            pts.append(p)
            p = p + b
    return pts


def certify_greedy(Y, b, pts):
    def least_at_least(t):
        c = [max(lo, t) for lo, hi in Y if hi >= t]
        return min(c) if c else None
    if not Y:
        need(not pts, 'greedy: points for empty set')
        return
    need(pts and pts[0] == Y[0][0] == min(lo for lo, _ in Y), 'greedy: first point not min Y')
    for k in range(1, len(pts)):
        need(pts[k] == least_at_least(pts[k - 1] + b), 'greedy: not least admissible')
    need(least_at_least(pts[-1] + b) is None, 'greedy: another point fits')


# ------------------------------------------------------------------ strips
def strips(alpha, b, lo, hi):
    """Half-open strips [alpha+kb, alpha+(k+1)b) meeting [lo,hi]; returns list of (x0,x1).
    Independent coverage proof: the first strip contains lo, consecutive strips abut,
    the last strip's right end exceeds hi."""
    k = (lo - alpha) // b          # floor
    k = int(k)
    need(alpha + k * b <= lo < alpha + (k + 1) * b, 'strips: first strip does not contain lo')
    out = []
    while alpha + k * b <= hi:
        out.append((alpha + k * b, alpha + (k + 1) * b))
        k += 1
    need(out[-1][1] > hi, 'strips: range not covered')
    return out
