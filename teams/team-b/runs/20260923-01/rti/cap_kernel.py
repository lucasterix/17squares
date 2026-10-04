"""cap_kernel.py -- exact line-capacity kernel (worker rti, own design; imports no other worker's code).

Python 3.12 standard library only.  Never run with -O.

Numbers.  The kernel is generic: every coordinate may be an int / Fraction, a K element
(kfield.K, exact algebraic number of E1's field) or a Jet p + q*tau over those.  All decisions go
through sgn(), which is exact for every type:
  * Fraction/int: exact;
  * K: exact (kfield: zero iff zero representative, else a rigorous enclosure decides);
  * Jet in mode 'lin' (a family that is EXACTLY affine in tau, tau in (0, tau0]): the sign must be
    the same at tau -> 0+ (lexicographic: sign p, else sign q) and at tau = tau0, else StructureBreak
    is raised with the break point -p/q (so the caller can shrink tau0).  A non-zero affine function
    with equal non-zero signs at 0+ and at tau0 has that sign on all of (0, tau0].
    Products are only allowed when one factor is tau-free (asserted), so every quantity computed
    along a translation family stays exactly affine in tau;
  * Jet in mode 'dual' (first-order jets, eps^2 = 0): lexicographic sign at 0+; this yields exact
    one-sided directional derivatives; a tie p = q = 0 of two different functions is reported
    through the counter DUAL_TIES (then the ordering at 0+ is decided by higher order terms).

Capacity.  Lines l_w = {z : n.z = w} parallel to a unit vector d, parametrised by t = d.z; (d, n)
orthonormal, so dA = dt dw.  Obstacles: the complement of the open container (0,L)^2, closed convex
polygons (the squares NOT in the family), and cut rays {t <= h} / {t >= h}.  For each w the set
l_w minus the obstacles is a finite union of open components sigma; the capacity is
    cap = integral over w in (w1, w2) of  sum_sigma floor(|sigma|)  dw.
Method: slabs between consecutive vertex levels (all obstacle vertices, container corners, w-range
ends); inside a slab every obstacle/container/cut end point is an affine function of w; every
pairwise crossing level of these functions is a further break point; on each open sub-slab the order
of all end points is constant, so the component structure (read at the midpoint) is constant and
each component length g(w) = alpha + beta*w is affine.  Layer cake: int floor(g) = sum_{k>=1}
|{w : g(w) >= k}|, each an interval computed exactly.
"""
from fractions import Fraction as Fr
import math

try:
    from kfield import K
except Exception:  # pragma: no cover
    K = None


class StructureBreak(Exception):
    def __init__(self, tau_star, msg=''):
        super().__init__(f'structure changes at tau = {float(tau_star) if tau_star is not None else None} {msg}')
        self.tau_star = tau_star


DUAL_TIES = [0]


def base_sign(x):
    if isinstance(x, (int, Fr)):
        return (x > 0) - (x < 0)
    if K is not None and isinstance(x, K):
        return x.sign()
    raise TypeError(type(x))


def base_floor(x):
    if isinstance(x, int):
        return x
    if isinstance(x, Fr):
        return math.floor(x)
    return x.floor()


def is_zero_base(x):
    if isinstance(x, (int, Fr)):
        return x == 0
    return x.is_zero()


class Jet:
    """p + q*tau.  mode 'lin' (exact affine family on (0, tau0]) or 'dual' (first-order jet)."""
    __slots__ = ('p', 'q', 'mode', 'tau0')

    def __init__(self, p, q=0, mode='lin', tau0=None):
        if isinstance(p, int):
            p = Fr(p)
        if isinstance(q, int):
            q = Fr(q)
        assert not isinstance(p, float) and not isinstance(q, float), 'float in Jet'
        self.p, self.q, self.mode, self.tau0 = p, q, mode, tau0

    def _mk(self, p, q):
        return Jet(p, q, self.mode, self.tau0)

    def _co(self, o):
        if isinstance(o, Jet):
            assert o.mode == self.mode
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
        if not isinstance(o, Jet):
            return self._mk(self.p * o, self.q * o)
        assert o.mode == self.mode
        if self.mode == 'lin':
            assert is_zero_base(self.q) or is_zero_base(o.q), 'lin mode: product of two tau-dependent factors'
        return self._mk(self.p * o.p, self.p * o.q + self.q * o.p)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if not isinstance(o, Jet):
            return self._mk(self.p / o, self.q / o)
        if self.mode == 'lin':
            assert is_zero_base(o.q), 'lin mode: division by a tau-dependent quantity'
            return self._mk(self.p / o.p, self.q / o.p)
        ip = 1 / o.p if isinstance(o.p, (int, Fr)) else o.p.inv()
        return self._mk(self.p * ip, (self.q * o.p - self.p * o.q) * ip * ip)

    def __rtruediv__(self, o):
        return self._co(o) / self

    def sign(self):
        sp = base_sign(self.p)
        s0 = sp if sp != 0 else base_sign(self.q)
        if self.mode == 'dual':
            return s0
        s1 = base_sign(self.p + self.q * self.tau0)
        if s0 == 0:
            return 0  # identically zero (p = q = 0)
        if s1 != s0:
            raise StructureBreak(-self.p / self.q, 'sign')
        return s0

    def floor(self):
        f = base_floor(self.p)
        exact = is_zero_base(self.p - f)
        if exact and base_sign(self.q) < 0:
            f -= 1
        if self.mode == 'lin':
            v = self.p + self.q * self.tau0
            f1 = base_floor(v)
            if f1 != f:
                k = max(f, f1)
                raise StructureBreak((k - self.p) / self.q, 'floor')
        return f

    def at(self, tau):
        return self.p + self.q * tau

    def __repr__(self):
        return f'Jet({float(self.p):.12g} + {float(self.q):.6g} tau)'


def sgn(x):
    if isinstance(x, Jet):
        return x.sign()
    return base_sign(x)


def floor_(x):
    if isinstance(x, Jet):
        return x.floor()
    return base_floor(x)


def lt(a, b):
    return sgn(b - a) > 0


def le(a, b):
    return sgn(b - a) >= 0


def is_zero(x):
    return sgn(x) == 0


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def dv(a, b):
    """exact division (ints are promoted to Fraction; never a float)."""
    if isinstance(a, int):
        a = Fr(a)
    if isinstance(b, int):
        b = Fr(b)
    return a / b


def safe_div(a, b):
    """a / b, except for a dual jet b = 0 + q*eps (q != 0), i.e. a quantity that vanishes at the
    base point but not along the motion (e.g. slopes of two edges that are parallel at the base and
    rotate relative to each other).  Then:
      * if a does not vanish at the base, the quotient is of order 1/eps: None ('at infinity');
      * if a = 0 + q'*eps, the quotient is q'/q + O(eps); its first-order term needs second-order
        data.  We return the finite base value q'/q (as a tau-free jet) and count the event in
        DUAL_TIES.  Such points only separate a component of length O(eps) (floor 0) from its
        complement, so the first-order capacity does not depend on their O(eps) position."""
    if isinstance(b, Jet) and b.mode == 'dual' and is_zero_base(b.p):
        if isinstance(a, Jet):
            ap, aq = a.p, a.q
        else:
            ap, aq = a, 0
        if not is_zero_base(ap):
            return None
        DUAL_TIES[0] += 1
        return Jet(dv(aq, b.q), 0, 'dual')
    return dv(a, b)


# ----------------------------------------------------------------------------- squares
def verts(q):
    """q = (cx, cy, c, s): closed unit square centre (cx, cy), edge directions (c, s), (-s, c)."""
    cx, cy, c, s = q
    hx, hy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - hx - vx, cy - hy - vy), (cx + hx - vx, cy + hy - vy),
            (cx + hx + vx, cy + hy + vy), (cx - hx + vx, cy - hy + vy)]


def sep_margin(P, Q):
    """max over edge normals of P and Q of the separation gap (>= 0 iff interiors disjoint for convex
    polygons with exact vertices).  Returns (True, axis) if some axis weakly separates."""
    for R in (P, Q):
        m = len(R)
        for k in range(m):
            a, b = R[k], R[(k + 1) % m]
            nrm = (b[1] - a[1], a[0] - b[0])
            p = [dot(nrm, v) for v in P]
            q = [dot(nrm, v) for v in Q]
            pmax = p[0]
            for x in p[1:]:
                if lt(pmax, x):
                    pmax = x
            qmin = q[0]
            for x in q[1:]:
                if lt(x, qmin):
                    qmin = x
            if le(pmax, qmin):
                return True
            pmin = p[0]
            for x in p[1:]:
                if lt(x, pmin):
                    pmin = x
            qmax = q[0]
            for x in q[1:]:
                if lt(qmax, x):
                    qmax = x
            if le(qmax, pmin):
                return True
    return False


def admissible(squares, L, check_unit=True):
    Ps = [verts(q) for q in squares]
    if check_unit:
        for q in squares:
            assert is_zero(q[2] * q[2] + q[3] * q[3] - 1), 'non-unit orientation'
    for P in Ps:
        for (x, y) in P:
            if not (le(0, x) and le(x, L) and le(0, y) and le(y, L)):
                return False
    for i in range(len(Ps)):
        for j in range(i + 1, len(Ps)):
            if not sep_margin(Ps[i], Ps[j]):
                return False
    return True


# ----------------------------------------------------------------------------- capacity
def _minmax(vals):
    lo = hi = vals[0]
    for x in vals[1:]:
        if lt(x, lo):
            lo = x
        if lt(hi, x):
            hi = x
    return lo, hi


def _sorted_unique(vals):
    """insertion sort with exact comparisons; drop exact duplicates."""
    out = []
    for v in vals:
        placed = False
        for i, u in enumerate(out):
            s = sgn(v - u)
            if s == 0:
                placed = True
                break
            if s < 0:
                out.insert(i, v)
                placed = True
                break
        if not placed:
            out.append(v)
    return out


BOX_DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def _edge_fns(poly, d, n, wm, dirs=None):
    """the two affine end-point functions t = alpha + beta*w of the chord of a convex polygon on
    l_w, valid on the open slab containing wm (wm strictly inside the polygon's w-range and not a
    vertex level).  Returns (lo_fn, hi_fn) with lo_fn(wm) < hi_fn(wm).
    dirs: optional tau-free edge direction vectors (used for the container, whose edge vectors
    (L, 0), ... depend on tau; the slope only depends on the direction)."""
    m = len(poly)
    fns = []
    for k in range(m):
        P, Q = poly[k], poly[(k + 1) % m]
        wP, wQ = dot(n, P), dot(n, Q)
        if is_zero(wP - wQ):
            continue
        lo_w, hi_w = (wP, wQ) if lt(wP, wQ) else (wQ, wP)
        if lt(lo_w, wm) and lt(wm, hi_w):
            if dirs is None:
                e = (Q[0] - P[0], Q[1] - P[1])
            else:
                e = dirs[k]
            beta = dv(dot(d, e), dot(n, e))
            alpha = dot(d, P) - wP * beta
            fns.append((alpha, beta))
    assert len(fns) == 2, f'convex polygon chord: {len(fns)} crossing edges'
    (a1, b1), (a2, b2) = fns
    v1, v2 = a1 + b1 * wm, a2 + b2 * wm
    if lt(v1, v2):
        return fns[0], fns[1]
    return fns[1], fns[0]


def capacity(L, obstacles, d, n, w_range=None, cut_lo=None, cut_hi=None, want_detail=False):
    """cap = int sum_sigma floor|sigma| dw  (see module doc).
    obstacles: list of convex polygons (vertex lists).  Container (0, L)^2.
    cut_lo = h: the half-plane {d.z <= h} is an obstacle;  cut_hi = h: {d.z >= h} is an obstacle.
    w_range = (w1, w2) or None (then the container's full w-range).
    Returns cap (and, if want_detail, a dict with the integral of sum |sigma| and the piece list)."""
    box = [(0, 0), (L, 0), (L, L), (0, L)]
    bw = [dot(n, v) for v in box]
    wlo, whi = _minmax(bw)
    if w_range is not None:
        if lt(wlo, w_range[0]):
            wlo = w_range[0]
        if lt(w_range[1], whi):
            whi = w_range[1]
    levels = [wlo, whi]
    obs_w = []
    for P in obstacles:
        ws = [dot(n, v) for v in P]
        lo, hi = _minmax(ws)
        obs_w.append((lo, hi))
        for x in ws:
            if lt(wlo, x) and lt(x, whi):
                levels.append(x)
    for x in bw:
        if lt(wlo, x) and lt(x, whi):
            levels.append(x)
    levels = _sorted_unique(levels)
    total = 0
    total_len = 0
    pieces = []
    for i in range(len(levels) - 1):
        a, b = levels[i], levels[i + 1]
        wm = dv(a + b, 2)
        # container chord
        c_lo, c_hi = _edge_fns(box, d, n, wm, BOX_DIRS)
        los = [c_lo]          # functions bounding the free set from below (max)
        his = [c_hi]          # from above (min)
        if cut_lo is not None:
            los.append((cut_lo, 0))
        if cut_hi is not None:
            his.append((cut_hi, 0))
        ints = []
        for P, (plo, phi) in zip(obstacles, obs_w):
            if lt(plo, wm) and lt(wm, phi):
                ints.append(_edge_fns(P, d, n, wm))
        fns = los + his + [f for iv in ints for f in iv]
        # break points: pairwise crossings inside (a, b)
        brk = [a, b]
        for x in range(len(fns)):
            for y in range(x + 1, len(fns)):
                (a1, b1), (a2, b2) = fns[x], fns[y]
                db = b1 - b2
                if is_zero(db):
                    continue
                wc = safe_div(a2 - a1, db)
                if wc is None:
                    continue
                if lt(a, wc) and lt(wc, b):
                    brk.append(wc)
        brk = _sorted_unique(brk)
        for j in range(len(brk) - 1):
            u0, u1 = brk[j], brk[j + 1]
            um = dv(u0 + u1, 2)

            def ev(f, u=um):
                return f[0] + f[1] * u
            lo_f = los[0]
            for f in los[1:]:
                if lt(ev(lo_f), ev(f)):
                    lo_f = f
            hi_f = his[0]
            for f in his[1:]:
                if lt(ev(f), ev(hi_f)):
                    hi_f = f
            if not lt(ev(lo_f), ev(hi_f)):
                continue
            # obstacle intervals meeting (lo, hi), sorted by lower end at um
            iv = []
            for (fa, fb) in ints:
                if lt(ev(fa), ev(hi_f)) and lt(ev(lo_f), ev(fb)):
                    iv.append((fa, fb))
            iv_sorted = []
            for it in iv:
                placed = False
                for k2, jt in enumerate(iv_sorted):
                    if lt(ev(it[0]), ev(jt[0])):
                        iv_sorted.insert(k2, it)
                        placed = True
                        break
                if not placed:
                    iv_sorted.append(it)
            comps = []
            cur = lo_f
            for (fa, fb) in iv_sorted:
                if lt(ev(cur), ev(fa)):
                    comps.append((cur, fa))
                if lt(ev(cur), ev(fb)):
                    cur = fb
            if lt(ev(cur), ev(hi_f)):
                comps.append((cur, hi_f))
            for (fl, fh) in comps:
                alpha = fh[0] - fl[0]
                beta = fh[1] - fl[1]
                g0 = alpha + beta * u0
                g1 = alpha + beta * u1
                piece = 0
                k = 1
                while True:
                    if is_zero(beta):
                        m = (u1 - u0) if le(k, alpha) else 0
                        if not le(k, alpha):
                            break
                    else:
                        uk = safe_div(k - alpha, beta)
                        if uk is None:
                            # beta infinitesimal and alpha - k not: constant sign on the sub-slab
                            if sgn(alpha - k) >= 0:
                                m = u1 - u0
                            else:
                                break
                        elif sgn(beta) > 0:
                            if le(uk, u0):
                                m = u1 - u0
                            elif lt(uk, u1):
                                m = u1 - uk
                            else:
                                break
                        else:
                            if le(u1, uk):
                                m = u1 - u0
                            elif lt(u0, uk):
                                m = uk - u0
                            else:
                                break
                    piece = piece + m
                    k += 1
                    assert k < 20
                total = total + piece
                if want_detail:
                    ln = dv(g0 + g1, 2) * (u1 - u0)
                    total_len = total_len + ln
                    pieces.append((u0, u1, fl, fh, piece))
    if want_detail:
        return total, {'len': total_len, 'pieces': pieces}
    return total


def chord_ge1_measure(poly, d, n, w_range=None):
    """exact measure of {w (in w_range) : the open chord of the convex polygon on l_w has length >= 1}."""
    ws = [dot(n, v) for v in poly]
    lo, hi = _minmax(ws)
    levels = [lo, hi]
    for x in ws:
        if lt(lo, x) and lt(x, hi):
            levels.append(x)
    if w_range is not None:
        for x in w_range:
            if lt(lo, x) and lt(x, hi):
                levels.append(x)
    levels = _sorted_unique(levels)
    tot = 0
    for i in range(len(levels) - 1):
        a, b = levels[i], levels[i + 1]
        if w_range is not None and not (le(w_range[0], a) and le(b, w_range[1])):
            continue
        wm = dv(a + b, 2)
        (a1, b1), (a2, b2) = _edge_fns(poly, d, n, wm)
        alpha, beta = a2 - a1, b2 - b1
        if is_zero(beta):
            if le(1, alpha):
                tot = tot + (b - a)
            continue
        u1 = dv(1 - alpha, beta)
        if sgn(beta) > 0:
            if le(u1, a):
                tot = tot + (b - a)
            elif lt(u1, b):
                tot = tot + (b - u1)
        else:
            if le(b, u1):
                tot = tot + (b - a)
            elif lt(a, u1):
                tot = tot + (u1 - a)
    return tot
