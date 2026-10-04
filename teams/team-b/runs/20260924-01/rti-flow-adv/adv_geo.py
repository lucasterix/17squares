"""adv_geo.py -- independent exact centre-region / strip / flow computation (worker rti-flow-adv).

Written from scratch (no producer code imported or copied). Numbers are affine jets
    x(tau) = p + q*sigma,  sigma = tau - tau_a,  p, q in K (adv_k.KE),
on a piece sigma in (0, DELTA] (closed right end) or (0, DELTA) (open right end); on a single
point the jets are constants (q = None).  EVERY branch of the computation is decided by J.sign():
the sign at sigma -> 0+ (lexicographic) is returned only if the value at the right end has the
same sign (or is zero at an open right end); otherwise Split(sigma*) is raised with the exact root
sigma* = -p/q in (0, DELTA].  An affine function whose sign at 0+ equals its sign at DELTA (or is
0 at an open DELTA) has that constant sign on the whole piece; hence every decision, and so the
whole computation path and all integer outputs, are the same for every tau of the piece.

Geometry (PROBLEM.tex conventions: closed squares, interiors disjoint, contact allowed):
  obstacle = closed square of side a, centre z, frame u = (c, s), v = (-s, c);
  forbidden centres of an axis core of side b: the OPEN octagon int(O + B_b):
      |x - zx| < hx, |y - zy| < hx, |u.(p - z)| < hu, |v.(p - z)| < hu,
      hx = (a*w + b)/2, hu = (a + b*w)/2, w = |c| + |s|;
  E_b = [b/2, L - b/2]^2 minus the union of the open octagons.
Vertical strip k (phase 0): I_k = [k b, (k+1) b); Y_k = y-projection of E_b cap (cl I_k x R).
Y_k is found by a height sweep: critical heights = ylo, yhi, octagon vertex heights, heights of
octagon boundary points on x = xa and x = xb, heights of common boundary points of two octagons
with x in [xa, xb]; the free predicate is evaluated exactly at every critical height and at the
midpoint of every gap.  Horizontal strips: the same on the configuration reflected in y = x.
nu_b by the greedy rule; cells (k, m) = [Y_k meets cl J_m], cross-checked against
[X_m meets cl I_k]; integer max flow by augmenting paths; min cut reported.
"""
from fractions import Fraction as Fr
import math

from adv_k import KE, kabs


class Split(Exception):
    def __init__(self, sigma):
        super().__init__('split')
        self.sigma = sigma


class _Ctx:
    delta = None      # KE > 0 on a piece; None on a point
    closed = True
    nsign = 0


CTX = _Ctx()


class J:
    __slots__ = ('p', 'q')

    def __init__(self, p, q=None):
        self.p = KE.of(p)
        if q is not None:
            q = KE.of(q)
            if q.is_zero():
                q = None
        self.q = q

    def __add__(self, o):
        if not isinstance(o, J):
            o = J(o)
        if self.q is None:
            q = o.q
        elif o.q is None:
            q = self.q
        else:
            q = self.q + o.q
        return J(self.p + o.p, q)

    __radd__ = __add__

    def __neg__(self):
        return J(-self.p, None if self.q is None else -self.q)

    def __sub__(self, o):
        if not isinstance(o, J):
            o = J(o)
        return self + (-o)

    def __rsub__(self, o):
        return J(o) - self

    def __mul__(self, o):
        if isinstance(o, J):
            if o.q is None:
                o = o.p
            elif self.q is None:
                return o * self.p
            else:
                raise RuntimeError('product of two non-constant jets')
        o = KE.of(o)
        return J(self.p * o, None if self.q is None else self.q * o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, J):
            if o.q is not None:
                raise RuntimeError('division by a non-constant jet')
            o = o.p
        o = KE.of(o)
        inv = o.inv()
        return J(self.p * inv, None if self.q is None else self.q * inv)

    def sign(self):
        CTX.nsign += 1
        sp = self.p.sign()
        if self.q is None:
            return sp
        if CTX.delta is None:
            raise RuntimeError('non-constant jet in point mode')
        s0 = sp if sp != 0 else self.q.sign()
        e = (self.p + self.q * CTX.delta).sign()
        if e == s0:
            return s0
        if e == 0 and not CTX.closed:
            return s0
        raise Split(-self.p / self.q)

    def at(self, sigma):
        return self.p if self.q is None else self.p + self.q * KE.of(sigma)

    def __float__(self):
        return float(self.p)


def lt(a, b):
    return (a - b).sign() < 0


def le(a, b):
    return (a - b).sign() <= 0


def eqj(a, b):
    return (a - b).sign() == 0


def jmax(a, b):
    return b if lt(a, b) else a


def jmin(a, b):
    return a if lt(a, b) else b


# ----------------------------------------------------------------------------- octagons
class Oct:
    """open octagon int(O + B_b) of an obstacle (zx, zy jets; c, s constants; a, b jets)."""

    def __init__(self, zx, zy, c, s, a, b):
        c, s = KE.of(c), KE.of(s)
        if c.is_zero() or s.is_zero():
            raise RuntimeError('axis-parallel obstacle not supported')
        w = kabs(c) + kabs(s)
        hx = (a * w + b) / 2
        hu = (a + b * w) / 2
        one, zero = KE.of(1), KE.of(0)
        # constraints n . p < d  (interior)
        cand = [
            ((one, zero), zx + hx),
            ((-one, zero), -zx + hx),
            ((zero, one), zy + hx),
            ((zero, -one), -zy + hx),
            ((c, s), zx * c + zy * s + hu),
            ((-c, -s), -(zx * c + zy * s) + hu),
            ((-s, c), -(zx * s) + zy * c + hu),
            ((s, -c), zx * s - zy * c + hu),
        ]
        # counter-clockwise order of the normals (floats only PROPOSE the order; verified exactly)
        cand.sort(key=lambda t: math.atan2(float(t[0][1]), float(t[0][0])))
        turn = 0.0
        for i in range(8):
            n1, n2 = cand[i][0], cand[(i + 1) % 8][0]
            cr = n1[0] * n2[1] - n1[1] * n2[0]
            if cr.sign() <= 0:
                raise RuntimeError('normal order not strictly CCW')
            a1 = math.atan2(float(n1[1]), float(n1[0]))
            a2 = math.atan2(float(n2[1]), float(n2[0]))
            turn += (a2 - a1) % (2 * math.pi)
        if abs(turn - 2 * math.pi) > 1e-9:
            raise RuntimeError('normals do not turn once')
        self.cons = cand
        self.zx, self.zy, self.hx = zx, zy, hx
        # vertices: V[i] = intersection of constraint i and i+1
        self.V = [line_meet(cand[i], cand[(i + 1) % 8]) for i in range(8)]
        # edge i runs from V[i-1] to V[i]
        self.inv_nx = [None if n[0].is_zero() else n[0].inv() for n, d in cand]

    def xmin(self):
        return self.zx - self.hx

    def xmax(self):
        return self.zx + self.hx

    def edges(self):
        for i in range(8):
            yield i, self.cons[i], self.V[i - 1], self.V[i]

    def chord(self, y):
        """open chord (l, r) at height y, or None if empty."""
        lo = hi = None
        for (n, d), inx in zip(self.cons, self.inv_nx):
            if inx is None:
                # n = (0, +-1): need ny*y < d
                if not lt(y * n[1], d):
                    return None
                continue
            bound = (d - y * n[1]) * inx
            if n[0].sign() > 0:
                hi = bound if hi is None else jmin(hi, bound)
            else:
                lo = bound if lo is None else jmax(lo, bound)
        if not lt(lo, hi):
            return None
        return lo, hi


def line_meet(e, f):
    (n1, d1), (n2, d2) = e, f
    det = n1[0] * n2[1] - n1[1] * n2[0]
    if det.is_zero():
        raise RuntimeError('parallel lines')
    inv = det.inv()
    x = (d1 * n2[1] - d2 * n1[1]) * inv
    y = (d2 * n1[0] - d1 * n2[0]) * inv
    return x, y


def on_segment(P, n, A, B):
    """P on the line of an edge with normal n: is P between the end points A, B (closed)?"""
    tx, ty = -n[1], n[0]
    tp = P[0] * tx + P[1] * ty
    ta = A[0] * tx + A[1] * ty
    tb = B[0] * tx + B[1] * ty
    if lt(tb, ta):
        ta, tb = tb, ta
    return le(ta, tp) and le(tp, tb)


# ----------------------------------------------------------------------------- strip projection
def covered(xa, xb, chords):
    """is the closed interval [xa, xb] contained in the union of the open intervals?"""
    cur = xa
    while True:
        best = None
        for l, r in chords:
            if lt(l, cur) and lt(cur, r):
                if best is None or lt(best, r):
                    best = r
        if best is None:
            return False
        cur = best
        if lt(xb, cur):
            return True


def free_at(y, xa, xb, octs):
    ch = []
    for o in octs:
        c = o.chord(y)
        if c is not None:
            ch.append(c)
    return not covered(xa, xb, ch)


def _sort_unique(hs):
    out = []
    for h in hs:
        # insertion into a sorted list with exact comparisons
        lo, hi = 0, len(out)
        while lo < hi:
            mid = (lo + hi) // 2
            sg = (h - out[mid]).sign()
            if sg == 0:
                lo = -1
                break
            if sg < 0:
                hi = mid
            else:
                lo = mid + 1
        if lo >= 0:
            out.insert(lo, h)
    return out


def projection(xa, xb, ylo, yhi, octs_all, stats=None):
    """Y = {y in [ylo, yhi] : exists x in [xa, xb] with (x, y) outside every open octagon}, as a
    sorted list of closed intervals (s, e), s <= e (points allowed)."""
    if lt(xb, xa) or lt(yhi, ylo):
        return []
    octs = [o for o in octs_all if lt(o.xmin(), xb) and lt(xa, o.xmax())]
    H = [ylo, yhi]
    for o in octs:
        for V in o.V:
            H.append(V[1])
        for i, (n, d), A, B in o.edges():
            if n[1].is_zero():
                continue
            iny = n[1].inv()
            for X in (xa, xb):
                y = (d - X * n[0]) * iny
                if on_segment((X, y), n, A, B):
                    H.append(y)
    for i in range(len(octs)):
        for j in range(i + 1, len(octs)):
            for _, e, A1, B1 in octs[i].edges():
                for _, f, A2, B2 in octs[j].edges():
                    det = e[0][0] * f[0][1] - e[0][1] * f[0][0]
                    if det.is_zero():
                        continue
                    P = line_meet(e, f)
                    if not (le(xa, P[0]) and le(P[0], xb)):
                        continue
                    if on_segment(P, e[0], A1, B1) and on_segment(P, f[0], A2, B2):
                        H.append(P[1])
    H = [h for h in H if le(ylo, h) and le(h, yhi)]
    H = _sort_unique(H)
    if stats is not None:
        stats['heights'] = stats.get('heights', 0) + len(H)
    pts = [free_at(h, xa, xb, octs) for h in H]
    gaps = [free_at((H[i] + H[i + 1]) / 2, xa, xb, octs) for i in range(len(H) - 1)]
    comps = []
    cur = None
    for i, h in enumerate(H):
        if pts[i]:
            if cur is None:
                cur = [h, h]
            else:
                cur[1] = h
        else:
            if cur is not None:
                comps.append(tuple(cur))
                cur = None
        if i < len(gaps):
            if gaps[i]:
                if not (pts[i] and pts[i + 1]):
                    raise RuntimeError('free gap with a non-free end point (closedness violated)')
                if cur is None:
                    cur = [h, h]
            else:
                if cur is not None:
                    comps.append(tuple(cur))
                    cur = None
    if cur is not None:
        comps.append(tuple(cur))
    return comps


def nu(comps, b):
    """greedy maximum number of points of the closed set with pairwise distance >= b."""
    if not comps:
        return 0, []
    pos = comps[0][0]
    picks = [pos]
    idx = 0
    while True:
        target = pos + b
        while idx < len(comps) and lt(comps[idx][1], target):
            idx += 1
        if idx == len(comps):
            return len(picks), picks
        pos = jmax(comps[idx][0], target)
        picks.append(pos)


def maxflow(capL, capR, edges):
    nL, nR = len(capL), len(capR)
    # nodes: 0 source, 1..nL left, nL+1..nL+nR right, nL+nR+1 sink
    N = nL + nR + 2
    S, T = 0, N - 1
    cap = [[0] * N for _ in range(N)]
    for k in range(nL):
        cap[S][1 + k] = capL[k]
    for m in range(nR):
        cap[1 + nL + m][T] = capR[m]
    for (k, m) in edges:
        cap[1 + k][1 + nL + m] = 1
    flow = 0
    while True:
        prev = [-1] * N
        prev[S] = S
        queue = [S]
        for u in queue:
            for v in range(N):
                if prev[v] < 0 and cap[u][v] > 0:
                    prev[v] = u
                    queue.append(v)
        if prev[T] < 0:
            break
        v = T
        while v != S:
            u = prev[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        flow += 1
    reach = [i for i in range(N) if prev[i] >= 0]
    cut_left = [i - 1 for i in reach if 1 <= i <= nL]
    cut_right = [i - 1 - nL for i in reach if nL + 1 <= i <= nL + nR]
    # min cut value = sum over unreachable left of capL + edges from reachable left to unreachable
    # right + sum over reachable right of capR
    cutval = sum(capL[k] for k in range(nL) if k not in cut_left)
    cutval += sum(1 for (k, m) in edges if k in cut_left and m not in cut_right)
    cutval += sum(capR[m] for m in cut_right)
    if cutval != flow:
        raise RuntimeError('max flow != min cut')
    return flow, (cut_left, cut_right)


# ----------------------------------------------------------------------------- one configuration
def strips(alpha, b, lo, hi):
    """closed hulls [x0, x1] of the half-open strips [alpha + k b, alpha + (k+1) b) that meet
    [lo, hi] (i.e. x0 <= hi and x1 > lo), in increasing order."""
    k = math.floor((float(lo) - float(alpha)) / float(b)) - 2
    if not le(alpha + b * (k + 1), lo):
        raise RuntimeError('strip start estimate too high')
    out = []
    while True:
        x0 = alpha + b * k
        x1 = alpha + b * (k + 1)
        if lt(hi, x0):
            break
        if lt(lo, x1):
            out.append((x0, x1))
        k += 1
    return out


def analyse(L, obstacles, a, b, stats=None, alpha=0, beta=0):
    """obstacles: list of (zx, zy, c, s) with zx, zy jets. Returns dict with capacities, flow.
    Vertical strips [alpha + k b, alpha + (k+1) b), horizontal strips [beta + m b, ...)."""
    half = b / 2
    ylo, yhi = half, L - half
    alpha, beta = J(alpha) if not isinstance(alpha, J) else alpha, J(beta) if not isinstance(beta, J) else beta
    octV = [Oct(zx, zy, c, s, a, b) for (zx, zy, c, s) in obstacles]
    octH = [Oct(zy, zx, s, c, a, b) for (zx, zy, c, s) in obstacles]
    SV = strips(alpha, b, ylo, yhi)
    SH = strips(beta, b, ylo, yhi)
    Y = [projection(jmax(x0, ylo), jmin(x1, yhi), ylo, yhi, octV, stats) for (x0, x1) in SV]
    X = [projection(jmax(y0, ylo), jmin(y1, yhi), ylo, yhi, octH, stats) for (y0, y1) in SH]
    capV = [nu(c, b)[0] for c in Y]
    capH = [nu(c, b)[0] for c in X]
    edges = []
    for k, (x0, x1) in enumerate(SV):
        for m, (y0, y1) in enumerate(SH):
            e1 = any(le(s, y1) and le(y0, e) for (s, e) in Y[k])
            e2 = any(le(s, x1) and le(x0, e) for (s, e) in X[m])
            if e1 != e2:
                raise RuntimeError(f'cell ({k},{m}) inconsistent between the two projections')
            if e1:
                edges.append((k, m))
    flow, cut = maxflow(capV, capH, edges)
    return {'capV': capV, 'capH': capH, 'sumV': sum(capV), 'sumH': sum(capH), 'flow': flow,
            'edges': edges, 'cut': cut, 'Y': Y, 'X': X}


def comps_float(comps):
    return [(round(float(s), 6), round(float(e), 6)) for s, e in comps]
