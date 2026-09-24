"""flowgeo.py -- exact available-centre region and bipartite strip/cell flow bound (worker rti-flow).

Python 3.12 standard library only.  Never run with -O (asserts are part of the checks).
Own code; it imports only kfield.py (a copy, with attribution, of the rti worker's exact field).
No master code is imported.

Numbers.  Every routine is generic in the number type:
  * fractions.Fraction / int                        exact;
  * kfield.K  (E1's number field, degree 18)         exact (zero iff zero representative, else a
                                                     rigorous enclosure decides the sign);
  * Jet  p + q*tau over Fraction or K, tau in (0, tau0]   ('lin' mode).  A family that is EXACTLY
    affine in tau.  sgn() returns the sign at tau -> 0+ (sign p, else sign q) and ASSERTS that the
    sign at tau = tau0 is the same, else raises StructureBreak.  A non-zero affine function with the
    same sign at 0+ and at tau0 has that sign on the whole interval (0, tau0]; hence every decision
    taken through sgn() is valid simultaneously for every tau in (0, tau0].  Products/quotients are
    only allowed when one factor is tau-free (asserted), so everything stays exactly affine;
  * float                                            DISCOVERY ONLY (never used by a certificate).

Geometry (conventions of PROBLEM.tex: closed squares, interiors pairwise disjoint, contact allowed).
An obstacle is a closed unit square  O = z + {p : |u.p| <= 1/2, |v.p| <= 1/2},  u = (c, s),
v = (-s, c), c^2 + s^2 = 1.  A placed square is axis-parallel of side b ("core").  Its interior
meets int O  iff  its centre lies in  int(O + [-b/2, b/2]^2)  (open Minkowski sum; both bodies
convex with non-empty interior).  O + [-b/2,b/2]^2 is the intersection of the eight closed
half-planes  n.(p - z) <= h(n):
    n in {+-e_x, +-e_y}:  h = (|c| + |s| + b)/2,        n in {+-u, +-v}:  h = (1 + b(|c| + |s|))/2
(support functions add; the edge normals of a Minkowski sum of two convex polygons are the union of
the edge normals).  So the forbidden set of O is the OPEN octagon {p : n.(p - z) < h(n) for all 8 n}.
The available-centre set is
    E_b = [b/2, L - b/2]^2  minus  the union of the open octagons            (compact).
"""
from fractions import Fraction as Fr
import math

try:
    from kfield import K
except Exception:  # pragma: no cover
    K = None


class StructureBreak(Exception):
    """raised when an affine quantity p + q*sigma changes sign inside the current piece; carries the
    exact root sigma_star = -p/q (relative to the left end of the piece)."""

    def __init__(self, sigma_star, msg=''):
        s = f'{float(sigma_star):.6g}' if sigma_star is not None else 'None'
        super().__init__(f'structure changes at sigma = {s} ({msg})')
        self.sigma_star = sigma_star


EPS_FLOAT = 1e-12   # discovery only
ALL_RELEVANT = False  # cross-check switch: True disables the relevance filter (every octagon relevant)


def base_sign(x):
    if isinstance(x, bool):
        raise TypeError('bool')
    if isinstance(x, int):
        return (x > 0) - (x < 0)
    if isinstance(x, Fr):
        return (x > 0) - (x < 0)
    if isinstance(x, float):
        return (x > EPS_FLOAT) - (x < -EPS_FLOAT)
    if K is not None and isinstance(x, K):
        return ksign(x)
    raise TypeError(type(x))


_FAST = {}


def _fast_pows(k):
    """[a^i * 2^(k(17-i))]_i for a = floor(2^k t0) (t0 in [a/2^k, (a+1)/2^k]; the bracket is the
    truncation of kfield's bisection bracket at higher precision, which it contains)."""
    if k not in _FAST:
        import kfield
        R = kfield.ROOT_T0
        R.refine(k)
        a = R.A >> (R.k - k)
        D = kfield.DEG
        _FAST[k] = [a ** i << (k * (D - 1 - i)) for i in range(D)]
    return _FAST[k]


def ksign(x):
    """exact sign of a K element (rigorous).  Fast path: for t0 in [a/2^k, (a+1)/2^k] (subset of
    [0, 1]),  |N(t0) - N(a/2^k)| <= 2^-k * sum_i i|n_i|  (mean value theorem), i.e. with
    M = 2^(17k) N(a/2^k):  |2^(17k) N(t0) - M| <= S 2^(16k).  If |M| > S 2^(16k) the sign of M is
    the sign of N(t0) (the denominator is positive).  Otherwise kfield's own routine decides."""
    n = x.n
    if not any(n):
        return 0
    S = sum(i * abs(c) for i, c in enumerate(n))
    for k in (64, 160):
        P = _fast_pows(k)
        M = 0
        for c, p in zip(n, P):
            if c:
                M += c * p
        if abs(M) > S << (k * 16):
            return 1 if M > 0 else -1
    return x.sign()


def is_zero_base(x):
    if isinstance(x, (int, Fr)):
        return x == 0
    if isinstance(x, float):
        return abs(x) <= EPS_FLOAT
    return x.is_zero()


class Jet:
    """p + q*sigma on a piece  sigma in (0, sigma0]  (ropen=False)  or  (0, sigma0)  (ropen=True);
    the family is EXACTLY affine in sigma.  sign(): lexicographic sign at 0+; asserted to be the sign
    at every point of the piece (checked at the right end: equal sign, or zero if the right end is
    open), else StructureBreak(root)."""
    __slots__ = ('p', 'q', 'tau0', 'ropen')

    def __init__(self, p, q, tau0, ropen=False):
        if isinstance(p, int):
            p = Fr(p)
        if isinstance(q, int):
            q = Fr(q)
        assert not isinstance(p, float) and not isinstance(q, float), 'float inside a Jet'
        self.p, self.q, self.tau0, self.ropen = p, q, tau0, ropen

    def _mk(self, p, q):
        return Jet(p, q, self.tau0, self.ropen)

    def _co(self, o):
        if isinstance(o, Jet):
            assert o.tau0 is self.tau0 or o.tau0 == self.tau0, 'two different pieces'
            assert o.ropen == self.ropen
            return o
        return self._mk(o, 0)

    def __add__(self, o):
        o = self._co(o)
        return self._mk(self.p + o.p, self.q + o.q)

    __radd__ = __add__

    def __neg__(self):
        return self._mk(-self.p, -self.q)

    def __sub__(self, o):
        o = self._co(o)
        return self._mk(self.p - o.p, self.q - o.q)

    def __rsub__(self, o):
        return self._co(o) - self

    def __mul__(self, o):
        if isinstance(o, Jet):
            o = self._co(o)
            assert is_zero_base(self.q) or is_zero_base(o.q), 'product of two tau-dependent factors'
            return self._mk(self.p * o.p, self.p * o.q + self.q * o.p)
        return self._mk(self.p * o, self.q * o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, Jet):
            assert is_zero_base(o.q), 'division by a tau-dependent quantity'
            o = o.p
        return self._mk(self.p / o, self.q / o)

    def sign(self):
        sp = base_sign(self.p)
        s0 = sp if sp != 0 else base_sign(self.q)
        if s0 == 0:
            return 0
        s1 = base_sign(self.p + self.q * self.tau0)
        if s1 == s0 or (self.ropen and s1 == 0):
            return s0
        raise StructureBreak(-self.p / self.q, 'sign change inside the piece')

    def at(self, sigma):
        return self.p + self.q * sigma

    def __float__(self):
        return float(self.p)

    def __repr__(self):
        return f'Jet({float(self.p):.12g} {float(self.q):+.6g}*sigma)'


def sgn(x):
    if isinstance(x, Jet):
        return x.sign()
    return base_sign(x)


def lt(a, b):
    return sgn(b - a) > 0


def le(a, b):
    return sgn(b - a) >= 0


def eq(a, b):
    return sgn(b - a) == 0


def xmax(a, b):
    return b if lt(a, b) else a


def xmin(a, b):
    return a if le(a, b) else b


def half(x):
    if isinstance(x, float):
        return x / 2
    return x * Fr(1, 2)


def absv(x):
    return -x if sgn(x) < 0 else x


# ----------------------------------------------------------------------------- inverses (cached)
_INV = {}


def inv(x):
    """exact inverse of a tau-free number (cached for K)."""
    if isinstance(x, Jet):
        assert is_zero_base(x.q), 'inverse of a tau-dependent quantity'
        x = x.p
    if isinstance(x, float):
        return 1.0 / x
    if isinstance(x, (int, Fr)):
        return Fr(1) / Fr(x)
    key = (tuple(x.n), x.d)
    r = _INV.get(key)
    if r is None:
        r = x.inv()
        assert (r * x - 1).is_zero(), 'K inverse check'
        _INV[key] = r
    return r


def mul_tf(a, t):
    """a * t where t is tau-free (a may be a Jet)."""
    return a * t


# ----------------------------------------------------------------------------- obstacles
class Obstacle:
    """closed square of side a (default 1): z + {|u.p| <= a/2, |v.p| <= a/2}, frame (c, s) tau-free
    (a may be affine in tau)."""

    def __init__(self, zx, zy, c, s, label=None, side=1):
        self.zx, self.zy, self.c, self.s, self.label, self.side = zx, zy, c, s, label, side

    def transposed(self):
        # reflection (x, y) -> (y, x): edge directions (s, c) and (c, -s) ~ frame (s, c)
        return Obstacle(self.zy, self.zx, self.s, self.c, self.label, self.side)

    def verts(self):
        cx, cy, c, s, a = self.zx, self.zy, self.c, self.s, self.side
        hx, hy = half(c * a), half(s * a)
        vx, vy = half(-s * a), half(c * a)
        return [(cx - hx - vx, cy - hy - vy), (cx + hx - vx, cy + hy - vy),
                (cx + hx + vx, cy + hy + vy), (cx - hx + vx, cy - hy + vy)]


def octagon(ob, b):
    """list of facets (nx, ny, d): closed half-plane nx*x + ny*y <= d; open octagon = all strict.
    nx, ny tau-free.  Obstacle side a:  axis normals h = (a w + b)/2, frame normals h = (a + b w)/2,
    w = |c| + |s|."""
    c, s, a = ob.c, ob.s, ob.side
    w = absv(c) + absv(s)
    if isinstance(c, float):
        ha, hf, one, zero = (a * w + b) / 2, (a + b * w) / 2, 1.0, 0.0
    else:
        ha, hf, one, zero = half(a * w + b), half(a + b * w), 1, 0
    out = []
    for (nx, ny, h) in ((one, zero, ha), (-one, zero, ha), (zero, one, ha), (zero, -one, ha),
                        (c, s, hf), (-c, -s, hf), (-s, c, hf), (s, -c, hf)):
        d = nx * ob.zx + ny * ob.zy + h
        out.append((nx, ny, d))
    return out


def num_key(x):
    if isinstance(x, Jet):
        return ('J', repr_key(x.p), repr_key(x.q))
    return repr_key(x)


def facet_key(nx, ny):
    return (repr_key(nx), repr_key(ny))


def repr_key(x):
    if isinstance(x, (int, Fr)):
        return ('Q', Fr(x))
    if isinstance(x, float):
        return ('F', x)
    return ('K', tuple(x.n), x.d)


_DET_INV = {}


def line_meet(f1, f2):
    """intersection of lines n1.p = d1, n2.p = d2 (n tau-free); None if parallel."""
    n1x, n1y, d1 = f1
    n2x, n2y, d2 = f2
    det = n1x * n2y - n1y * n2x
    if is_zero_base(det if not isinstance(det, Jet) else det.p):
        return None
    key = (facet_key(n1x, n1y), facet_key(n2x, n2y))
    di = _DET_INV.get(key)
    if di is None:
        di = inv(det)
        _DET_INV[key] = di
    x = (d1 * n2y - d2 * n1y) * di
    y = (n1x * d2 - n2x * d1) * di
    return (x, y)


def in_closed(fac, p):
    return all(sgn(nx * p[0] + ny * p[1] - d) <= 0 for (nx, ny, d) in fac)


# ----------------------------------------------------------------------------- chords
def chord_forms(fac):
    """per facet: ('h', ny, d) for a horizontal facet (nx = 0), else (sx, A0, B) with the facet's
    x-bound  x = A0 - B*y  (A0 = d/nx, B = ny/nx; B = None if ny = 0), sx = sign(nx): x < bound if sx > 0, x > bound if
    sx < 0 (strict: open octagon)."""
    out = []
    for (nx, ny, d) in fac:
        sx = sgn(nx)
        if sx == 0:
            out.append(('h', ny, d))
        else:
            ix = inv(nx)
            B = ny * ix
            out.append((sx, d * ix, None if sgn(B) == 0 else B))
    return out


def chord(forms, y):
    """open interval (lo, hi) of the open octagon on the horizontal line at height y, or None."""
    lo = hi = None
    for f in forms:
        if f[0] == 'h':
            if not lt(f[1] * y, f[2]):
                return None
            continue
        sx, A0, B = f
        val = A0 if B is None else A0 - B * y
        if sx > 0:
            hi = val if hi is None or lt(val, hi) else hi
        else:
            lo = val if lo is None or lt(lo, val) else lo
    assert lo is not None and hi is not None
    if not lt(lo, hi):
        return None
    return (lo, hi)


def line_free_point(facs, xa, xb, y):
    """a point x in [xa, xb] with (x, y) in no open octagon, or None if [xa, xb] is covered."""
    ivs = []
    for fac in facs:
        ch = chord(fac, y)
        if ch is not None:
            ivs.append(ch)
    x = xa
    while True:
        best = None
        for (lo, hi) in ivs:
            if lt(lo, x) and lt(x, hi):
                if best is None or lt(best, hi):
                    best = hi
        if best is None:
            return x          # x is uncovered and x <= xb (checked below / at entry)
        x = best
        if lt(xb, x):
            return None


# ----------------------------------------------------------------------------- merge sort
def msort(vals):
    """exact merge sort with duplicate removal (exact equality)."""
    if len(vals) <= 1:
        return list(vals)
    m = len(vals) // 2
    a, b = msort(vals[:m]), msort(vals[m:])
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        s = sgn(b[j] - a[i])
        if s > 0:
            out.append(a[i]); i += 1
        elif s < 0:
            out.append(b[j]); j += 1
        else:
            out.append(a[i]); i += 1; j += 1
    out.extend(a[i:]); out.extend(b[j:])
    return out


# ----------------------------------------------------------------------------- the region
class Region:
    """E_b for obstacles `obs` in [0, L]^2, axis-parallel cores of side b.  Precomputes the facets,
    the x-ranges of the octagons, and the facet/facet crossing points of different octagons lying
    on the boundary of both closed octagons."""

    def __init__(self, obs, L, b):
        self.obs, self.L, self.b = obs, L, b
        self.facs = [octagon(o, b) for o in obs]
        self.forms = [chord_forms(f) for f in self.facs]
        self.lo = half(b)
        self.hi = L - half(b)
        # vertex coordinates of each octagon (superset: obstacle vertex coordinate +- b/2)
        self.vy, self.vx = [], []
        for o in obs:
            ys, xs = [], []
            for (px, py) in o.verts():
                ys += [py - half(b), py + half(b)]
                xs += [px - half(b), px + half(b)]
            self.vy.append(ys)
            self.vx.append(xs)
        # crossing points of facets of different octagons, on both closed octagons
        self.cross = []
        n = len(self.facs)
        for i in range(n):
            for j in range(i + 1, n):
                for f1 in self.facs[i]:
                    for f2 in self.facs[j]:
                        p = line_meet(f1, f2)
                        if p is None:
                            continue
                        try:
                            keep = in_closed(self.facs[i], p) and in_closed(self.facs[j], p)
                        except StructureBreak:
                            keep = True       # generous: an extra critical level is harmless
                        if keep:
                            self.cross.append((i, j, p))

    def relevant(self, xa, xb):
        """indices of octagons whose open interior may meet the closed strip [xa, xb] x R (exact:
        min_x < xb and max_x > xa; generous on a structure change).  The others have every chord
        inside an open interval disjoint from [xa, xb], so they never cover a point of the strip."""
        if ALL_RELEVANT:
            return list(range(len(self.facs)))
        out = []
        for j in range(len(self.facs)):
            xs = self.vx[j]
            try:
                mn = mx = xs[0]
                for x in xs[1:]:
                    mn = x if lt(x, mn) else mn
                    mx = x if lt(mx, x) else mx
                keep = lt(mn, xb) and lt(xa, mx)
            except StructureBreak:
                keep = True
            if keep:
                out.append(j)
        return out

    def critical_heights(self, xa, xb, rel):
        """a finite set of heights containing: lo, hi; every vertex height of a relevant octagon;
        every height where a boundary point of a relevant octagon lies on x = xa or x = xb; every
        height of a common boundary point of two relevant octagons with x in [xa, xb].  Between two
        consecutive such heights the order of all chord end points and xa, xb is constant."""
        H = [self.lo, self.hi]
        cand = []
        for j in rel:
            cand += self.vy[j]
            fac = self.facs[j]
            for (nx, ny, d) in fac:
                if sgn(ny) != 0:
                    for x in (xa, xb):
                        y = (d - nx * x) * inv(ny)
                        try:
                            keep = in_closed(fac, (x, y))
                        except StructureBreak:
                            keep = True
                        if keep:
                            cand.append(y)
        rs = set(rel)
        for (i, j, (px, py)) in self.cross:
            if i in rs and j in rs:
                try:
                    if le(xa, px) and le(px, xb):
                        cand.append(py)
                except StructureBreak:
                    cand.append(py)
        for y in cand:
            try:
                if lt(self.lo, y) and lt(y, self.hi):
                    H.append(y)
            except StructureBreak:
                H.append(y)
        return msort(H)

    def projection(self, x0, x1):
        """vertical projection of E_b intersected with the closed strip [x0, x1] x R:
        list of closed intervals [a, b] (a == b allowed: isolated point), sorted, disjoint.
        Returns (intervals, witness) where witness maps each interval to one free point per cell.
        Memoised on the exact strip end points."""
        key = (num_key(x0), num_key(x1))
        memo = self.__dict__.setdefault('_memo', {})
        if key not in memo:
            memo[key] = self._projection(x0, x1)
        return memo[key]

    def _projection(self, x0, x1):
        xa, xb = xmax(x0, self.lo), xmin(x1, self.hi)
        if lt(xb, xa) or lt(self.hi, self.lo):
            return [], []
        rel = self.relevant(xa, xb)
        facs = [self.forms[j] for j in rel]
        H = self.critical_heights(xa, xb, rel)
        # every level must lie in [lo, hi]
        assert eq(H[0], self.lo) and eq(H[-1], self.hi)
        n = len(H)
        wit = []
        out = []
        # Y = union of the closures of the free open cells, plus the free critical points
        for k in range(n):
            x = line_free_point(facs, xa, xb, H[k])
            if x is not None:
                wit.append(('point', H[k], x))
                out.append((H[k], H[k]))
            if k + 1 < n:
                ym = half(H[k] + H[k + 1])
                xm = line_free_point(facs, xa, xb, ym)
                if xm is not None:
                    wit.append(('cell', H[k], H[k + 1], ym, xm))
                    out.append((H[k], H[k + 1]))
        # consistency (exact types only): the closure of a free open cell consists of free points
        if not isinstance(self.b, float):
            pts = [w[1] for w in wit if w[0] == 'point']
            for w in wit:
                if w[0] == 'cell':
                    for e in (w[1], w[2]):
                        assert any(eq(e, p) for p in pts), 'closure of a free cell not free'
        # merge overlapping/touching closed intervals (input sorted by left end)
        merged = []
        for (a, b2) in out:
            if merged and le(a, merged[-1][1]):
                if lt(merged[-1][1], b2):
                    merged[-1] = (merged[-1][0], b2)
            else:
                merged.append((a, b2))
        return merged, wit


def greedy(ivs, b):
    """nu_b of a finite union of closed intervals (sorted, disjoint): greedy points."""
    pts = []
    nxt = None
    for (a, e) in ivs:
        while True:
            cand = a if nxt is None or le(nxt, a) else nxt
            if le(cand, e):
                pts.append(cand)
                nxt = cand + b
            else:
                break
            if not le(nxt, e):
                break
    return pts


def meets(ivs, y0, y1):
    """does the union of closed intervals meet the closed interval [y0, y1]?"""
    for (a, e) in ivs:
        if le(a, y1) and le(y0, e):
            return True
    return False


# ----------------------------------------------------------------------------- flow
def max_flow(cap_v, cap_h, edges):
    """integer max flow source -> V strips (cap_v) -> cells (cap 1, edges (k, m)) -> H strips (cap_h)
    -> sink.  Returns (value, flow dict on edges, min cut (S side sets))."""
    nv, nh = len(cap_v), len(cap_h)
    # node ids: 0 source, 1..nv V, nv+1..nv+nh H, nv+nh+1 sink
    N = nv + nh + 2
    sink = N - 1
    cap = {}

    def add(u, w, c):
        cap[(u, w)] = cap.get((u, w), 0) + c
        cap.setdefault((w, u), 0)
    for k in range(nv):
        add(0, 1 + k, cap_v[k])
    for m in range(nh):
        add(1 + nv + m, sink, cap_h[m])
    for (k, m) in edges:
        add(1 + k, 1 + nv + m, 1)
    adj = {}
    for (u, w) in cap:
        adj.setdefault(u, []).append(w)
    flow = 0
    while True:
        par = {0: None}
        q = [0]
        while q and sink not in par:
            u = q.pop(0)
            for w in adj.get(u, []):
                if w not in par and cap[(u, w)] > 0:
                    par[w] = u
                    q.append(w)
        if sink not in par:
            break
        path = []
        w = sink
        while par[w] is not None:
            path.append((par[w], w))
            w = par[w]
        f = min(cap[e] for e in path)
        for (u, w) in path:
            cap[(u, w)] -= f
            cap[(w, u)] += f
        flow += f
    S = set(par.keys())
    used = [(k, m) for (k, m) in edges if cap[(1 + nv + m, 1 + k)] > 0]
    cutV = [k for k in range(nv) if (1 + k) in S]
    cutH = [m for m in range(nh) if (1 + nv + m) in S]
    return flow, used, (cutV, cutH)


def strips(alpha, b, lo, hi):
    """half-open strips [alpha + k b, alpha + (k+1) b) meeting [lo, hi]; returns list of (k, x0, x1)."""
    # a starting index safely below the first strip meeting [lo, hi] (float estimate, then exact
    # tests below decide which strips are listed; starting 2 strips early is harmless)
    k = math.floor((float(lo) - float(alpha)) / float(b)) - 2
    out = []
    while True:
        x0 = alpha + k * b
        x1 = x0 + b
        if lt(hi, x0):
            break
        if lt(lo, x1):
            out.append((k, x0, x1))
        k += 1
    return out


def flow_bound(reg_v, reg_h, alpha, beta, detail=False):
    """strip/cell flow bound for the region (reg_v: E_b; reg_h: the transposed region).
    Vertical strips [alpha + k b, alpha + (k+1) b); horizontal strips [beta + m b, ...)."""
    b = reg_v.b
    VS = strips(alpha, b, reg_v.lo, reg_v.hi)
    HS = strips(beta, b, reg_h.lo, reg_h.hi)
    Yv = [reg_v.projection(x0, x1)[0] for (_, x0, x1) in VS]
    Xh = [reg_h.projection(y0, y1)[0] for (_, y0, y1) in HS]
    cap_v = [len(greedy(Y, b)) for Y in Yv]
    cap_h = [len(greedy(X, b)) for X in Xh]
    edges = []
    for i, (_, x0, x1) in enumerate(VS):
        for j, (_, y0, y1) in enumerate(HS):
            if meets(Yv[i], y0, y1):
                edges.append((i, j))
    val, used, cut = max_flow(cap_v, cap_h, edges)
    if detail:
        return val, {'VS': VS, 'HS': HS, 'Yv': Yv, 'Xh': Xh, 'cap_v': cap_v, 'cap_h': cap_h,
                     'edges': edges, 'used': used, 'cut': cut}
    return val
