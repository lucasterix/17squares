"""p2-s12c-slide4 CHECKER 2 (independent of search.py and check1.py; imports neither).

Libraries: numpy float64 interval arithmetic with OUTWARD rounding (every +,-,* result widened by one ulp with
np.nextafter, which is rigorous for IEEE round-to-nearest), gmpy2 (MPFR) for directed-rounding enclosures of
cos/sin/atan/pi at exact dyadic or rational points, fractions.Fraction for the E1 data (own interval-Horner loader).
Formulation: VERTEX form of the separating-axis criterion (a line separates iff all four vertices of the other
square are on its far side), natural interval extension; an undecided leaf is bisected (depth <= 10) and every part
must satisfy the same code.  Tiling: breadth-first top-down reconstruction splitting at the LAST admissible coordinate, plus exact
volume sums with Python integers.  Root list re-derived from the s12b bins (own index arithmetic).

Usage: check2.py cert.npz NAME       (NAME: hard-coded domain table below)
"""
import sys, json, time, hashlib
from fractions import Fraction as Fr
import numpy as np
import gmpy2
from gmpy2 import mpfr

UNIT = 1 << 20
BINS = 1 << 13
DOM = {
    "S0_d03": ("S0", Fr(3, 100), None, None, None),
    "S0_d02": ("S0", Fr(2, 100), None, None, None),
    "SA_d03_c14": ("SA", Fr(3, 100), Fr(-14, 100), None, None),
    "SA_d03_c13": ("SA", Fr(3, 100), Fr(-13, 100), None, None),
    "SA_d02_c14": ("SA", Fr(2, 100), Fr(-14, 100), None, None),
    "SB_d03_u16_c14_w": ("SB", Fr(3, 100), Fr(-14, 100), Fr(-16, 100), (Fr(13, 25), Fr(123, 100))),
    "SB_d03_u15_c14_w": ("SB", Fr(3, 100), Fr(-14, 100), Fr(-15, 100), (Fr(13, 25), Fr(123, 100))),
    "SB_d02_u16_c14": ("SB", Fr(2, 100), Fr(-14, 100), Fr(-16, 100), None),
    "SA_d03_c12": ("SA", Fr(3, 100), Fr(-12, 100), None, None),
    "SB_d03_u12_c14_w": ("SB", Fr(3, 100), Fr(-14, 100), Fr(-12, 100), (Fr(13, 25), Fr(123, 100))),
    "SA_d03_c14_noR2": ("SA", Fr(3, 100), Fr(-14, 100), None, None),
    "SA_d03_c14_nofloor": ("SA", Fr(3, 100), Fr(-14, 100), None, None),
    "SB_d03_u16_c14_w_no13": ("SB", Fr(3, 100), Fr(-14, 100), Fr(-16, 100), (Fr(13, 25), Fr(123, 100))),
}
NOT_ALLOWED = {"SA_d03_c14_noR2": (33,), "SA_d03_c14_nofloor": (32,), "SB_d03_u16_c14_w_no13": (20, 21, 22, 30, 31, 40)}
RECT = (Fr(1, 2), Fr(499, 500), Fr(1, 10), Fr(9, 10))
OBSTACLES = {"S0": ([6], []), "SA": ([3, 12, 8], [6, 12, 3]), "SB": ([8, 16, 5, 0, 3], [3, 12, 8])}
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
E1SHA = "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
BINPATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4/inputs/final_bins_r0.03_L4.npz"  # copy of s12b-types/data (same SHA-256)
BINSHA = "f3c85de92ed3ef427a47685a5cfd978c72ee08bdf1b718f00c77322783330888"
INF = np.inf


# ------------------------------------------------------------ outward-rounded float intervals (numpy)
def dn(x):
    return np.nextafter(x, -INF)


def up(x):
    return np.nextafter(x, INF)


class I:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = np.asarray(lo, np.float64)
        self.hi = np.asarray(lo if hi is None else hi, np.float64)

    def __add__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(dn(self.lo + o.lo), up(self.hi + o.hi))

    def __sub__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(dn(self.lo - o.hi), up(self.hi - o.lo))

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __mul__(self, o):
        o = o if isinstance(o, I) else I(o)
        p = np.stack([self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi])
        return I(dn(p.min(0)), up(p.max(0)))

    def half(self):
        return I(self.lo * 0.5, self.hi * 0.5)       # exact (power of two), no underflow in our ranges

    def sq_hi(self):
        a = np.maximum(np.abs(self.lo), np.abs(self.hi))
        return up(a * a)


def frac_to_I(q):
    """exact rational -> float interval containing it."""
    f = float(q)
    lo = f if Fr(f) <= q else float(np.nextafter(f, -INF))
    hi = f if Fr(f) >= q else float(np.nextafter(f, INF))
    return lo, hi


# ------------------------------------------------------------ E1 (own loader)
_raw = open(E1PATH, "rb").read()
assert hashlib.sha256(_raw).hexdigest() == E1SHA
_E = json.loads(_raw)
_ta, _tb = (Fr(s) for s in _E["t0_isolating_interval"])
_P = [int(c) for c in _E["P_t_desc"]]


def _peval(t):
    r = Fr(0)
    for c in _P:
        r = r * t + c
    return r


assert _peval(_ta) < 0 < _peval(_tb) and 0 < _ta < _tb


def _horner(coeffs):
    lo = hi = Fr(0)
    for c in reversed([Fr(s) for s in coeffs]):
        cands = [lo * _ta, lo * _tb, hi * _ta, hi * _tb]
        lo, hi = min(cands) + c, max(cands) + c
    return lo, hi


E1P = {}
for rec in _E["squares"]:
    i = rec["i"]
    xl, xh = _horner(rec["x"]); yl, yh = _horner(rec["y"])
    cl, ch = _horner(rec["cos"]); sl, sh = _horner(rec["sin"])
    E1P[i] = dict(x=(xl, xh), y=(yl, yh), c=(cl, ch), s=(sl, sh))


def mp_dn(f, x):
    with gmpy2.context(precision=53, round=gmpy2.RoundDown):
        return float(f(x))


def mp_up(f, x):
    with gmpy2.context(precision=53, round=gmpy2.RoundUp):
        return float(f(x))


PI_LO = mp_dn(lambda _: gmpy2.const_pi(), 0); PI_HI = mp_up(lambda _: gmpy2.const_pi(), 0)
HP_LO, HP_HI = PI_LO / 2, PI_HI / 2


def theta_E1(i):
    """interval of the E1 chart angle: tilted squares 2*atan(t0) (t0 in [ta, tb]), square 7 via atan2 of its K-data,
    axis squares (cos = 1, sin = 0 exactly) 0."""
    c, s = E1P[i]["c"], E1P[i]["s"]
    if c == (1, 1) and s == (0, 0):
        return 0.0, 0.0
    if i in (0, 3, 4, 5, 8, 13):
        with gmpy2.context(precision=200, round=gmpy2.RoundDown):
            lo = 2 * gmpy2.atan(mpfr(_ta.numerator) / mpfr(_ta.denominator))
        with gmpy2.context(precision=200, round=gmpy2.RoundUp):
            hi = 2 * gmpy2.atan(mpfr(_tb.numerator) / mpfr(_tb.denominator))
        return float(dn(float(lo))), float(up(float(hi)))
    raise ValueError(i)


# cross-check of the tilted angle with the K-data of square 8: cos(theta) in its cos interval
_tl, _th = theta_E1(8)
assert mp_dn(gmpy2.cos, _th) <= float(E1P[8]["c"][1]) + 1e-15 and mp_up(gmpy2.cos, _tl) >= float(E1P[8]["c"][0]) - 1e-15

UBX = frac_to_I(E1P[8]["c"][0])[0], frac_to_I(E1P[8]["c"][1])[1]
UBY = frac_to_I(E1P[8]["s"][0])[0], frac_to_I(E1P[8]["s"][1])[1]
assert UBX[0] > 0 and UBY[0] > 0


# ------------------------------------------------------------ trig enclosures on angle intervals
_cache = {}


def _pt(t):
    """enclosures of cos, sin at the exact dyadic point t/2^20."""
    if t not in _cache:
        x = mpfr(int(t)) / UNIT        # exact (|t| < 2^53)
        _cache[t] = (mp_dn(gmpy2.cos, x), mp_up(gmpy2.cos, x), mp_dn(gmpy2.sin, x), mp_up(gmpy2.sin, x))
    return _cache[t]


def trig_int(t0, t1):
    """t0 <= t1 integer arrays (units 2^-20), all within [-3/2, 3/2]: interval enclosures of cos and sin on
    [t0, t1]/2^20.  sin is increasing there; cos has its only maximum (1) at 0."""
    assert np.all(np.abs(t0) <= 3 * UNIT // 2) and np.all(np.abs(t1) <= 3 * UNIT // 2) and np.all(t0 <= t1)
    u = np.unique(np.concatenate([t0, t1]))
    tab = np.array([_pt(int(v)) for v in u]).reshape(-1, 4)
    a = tab[np.searchsorted(u, t0)]; b = tab[np.searchsorted(u, t1)]
    slo, shi = a[:, 2], b[:, 3]
    clo = np.minimum(a[:, 0], b[:, 0])
    chi = np.where((t0 <= 0) & (t1 >= 0), 1.0, np.maximum(a[:, 1], b[:, 1]))
    return I(clo, chi), I(slo, shi)


def trig_float_int(lo, hi):
    """enclosures of cos, sin on a float interval [lo, hi] within [-3/2, 3/2] (scalars)."""
    x0, x1 = mpfr(lo), mpfr(hi)
    cl = min(mp_dn(gmpy2.cos, x0), mp_dn(gmpy2.cos, x1))
    ch = 1.0 if lo <= 0 <= hi else max(mp_up(gmpy2.cos, x0), mp_up(gmpy2.cos, x1))
    return (cl, ch), (mp_dn(gmpy2.sin, x0), mp_up(gmpy2.sin, x1))


# ------------------------------------------------------------ square boxes
class SqBox:
    """n boxes of poses: x, y intervals and cos/sin enclosures over the angle interval."""

    def __init__(self, x, y, c, s, n):
        self.x, self.y, self.c, self.s, self.n = x, y, c, s, n

    @staticmethod
    def from_int(B):
        x = I(B[:, 0] / UNIT, B[:, 1] / UNIT)          # exact: integers < 2^53 scaled by a power of two
        y = I(B[:, 2] / UNIT, B[:, 3] / UNIT)
        c, s = trig_int(B[:, 4], B[:, 5])
        return SqBox(x, y, c, s, len(B))

    @staticmethod
    def core(i, delta, n):
        dlo, dhi = frac_to_I(delta)
        xl = dn(frac_to_I(E1P[i]["x"][0])[0] - dhi); xh = up(frac_to_I(E1P[i]["x"][1])[1] + dhi)
        yl = dn(frac_to_I(E1P[i]["y"][0])[0] - dhi); yh = up(frac_to_I(E1P[i]["y"][1])[1] + dhi)
        tl, th = theta_E1(i)
        tl = float(dn(tl - dhi)); th = float(up(th + dhi))
        (cl, ch), (sl, sh) = trig_float_int(tl, th)
        o = np.ones(n)
        return SqBox(I(xl * o, xh * o), I(yl * o, yh * o), I(cl * o, ch * o), I(sl * o, sh * o), n)

    def take(self, m):
        f = lambda v: I(v.lo[m], v.hi[m])
        return SqBox(f(self.x), f(self.y), f(self.c), f(self.s), int(np.count_nonzero(m)) if m.dtype == bool else len(m))


EPSV = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def vertex(Q, k):
    e1, e2 = EPSV[k]
    dx = (Q.c * I(float(e1)) - Q.s * I(float(e2))).half()
    dy = (Q.s * I(float(e1)) + Q.c * I(float(e2))).half()
    return Q.x + dx, Q.y + dy


def normal(O, m):
    if m == 0:
        return O.c, O.s
    if m == 1:
        return -O.s, O.c
    if m == 2:
        return -O.c, -O.s
    return O.s, -O.c


def overlap_v(A, B):
    """certain interior overlap for every pose pair (vertex form + centre-distance test)."""
    ok = np.ones(A.n, bool)
    for O, Q in ((A, B), (B, A)):
        verts = [vertex(Q, k) for k in range(4)]
        for m in range(4):
            nx, ny = normal(O, m)
            some = np.zeros(A.n, bool)
            for (px, py) in verts:
                V = nx * (px - O.x) + ny * (py - O.y)
                some |= V.hi < 0.5
            ok &= some
    dx = B.x - A.x; dy = B.y - A.y
    close = up(dx.sq_hi() + dy.sq_hi()) < 1.0
    return ok | close


def below_floor(Q):
    """every pose: some vertex has y < 0."""
    r = np.zeros(Q.n, bool)
    for k in range(4):
        _, py = vertex(Q, k)
        r |= py.hi < 0
    return r


def left_of_wall(Q):
    r = np.zeros(Q.n, bool)
    for k in range(4):
        px, _ = vertex(Q, k)
        r |= px.hi < 0
    return r


def rect_inside(Q):
    """RECT inside the closed square for every pose: all edge functionals <= 1/2 at the 4 corners."""
    xa, xb, ya, yb = (frac_to_I(v) for v in RECT)
    ok = np.ones(Q.n, bool)
    for m in range(4):
        nx, ny = normal(Q, m)
        for (qx, qy) in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
            V = nx * (I(qx[0], qx[1]) - Q.x) + ny * (I(qy[0], qy[1]) - Q.y)
            ok &= V.hi <= 0.5
    return ok


def rect_overlap(Q):
    """interior of the square meets RECT for every pose (vertex-form SAT with the 4 rectangle edges + 4 square lines)."""
    xa, xb, ya, yb = (frac_to_I(v) for v in RECT)
    verts = [vertex(Q, k) for k in range(4)]
    ok = np.ones(Q.n, bool)
    # rectangle edges: x = xb (square right of it), x = xa (square left), y = yb, y = ya
    ok &= np.any([px.hi < xb[0] for px, _ in verts], 0)
    ok &= np.any([px.lo > xa[1] for px, _ in verts], 0)
    ok &= np.any([py.hi < yb[0] for _, py in verts], 0)
    ok &= np.any([py.lo > ya[1] for _, py in verts], 0)
    for m in range(4):
        nx, ny = normal(Q, m)
        some = np.zeros(Q.n, bool)
        for (qx, qy) in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
            V = nx * (I(qx[0], qx[1]) - Q.x) + ny * (I(qy[0], qy[1]) - Q.y)
            some |= V.hi < 0.5
        ok &= some
    return ok


def uB_range(Q, i):
    """interval of uB.(a - a_i^E1)."""
    ex = frac_to_I(E1P[i]["x"][0])[0], frac_to_I(E1P[i]["x"][1])[1]
    ey = frac_to_I(E1P[i]["y"][0])[0], frac_to_I(E1P[i]["y"][1])[1]
    return I(UBX[0], UBX[1]) * (Q.x - I(ex[0], ex[1])) + I(UBY[0], UBY[1]) * (Q.y - I(ey[0], ey[1]))


# ------------------------------------------------------------ decisions
class Dom:
    def __init__(self, name):
        self.name = name
        self.stage, self.delta, self.c13, self.umin, self.win = DOM[name]
        self.obsX, self.obsY = OBSTACLES[self.stage]
        raw = open(BINPATH, "rb").read()
        assert hashlib.sha256(raw).hexdigest() == BINSHA, "bins hash"
        z = np.load(BINPATH)
        self.b = {k: np.asarray(z["b" + k], np.int64) for k in ("2", "9", "13", "4")}
        b13 = self.b["13"]
        self.off13 = b13.min(0)
        shp = b13.max(0) - self.off13 + 1
        self.occ13 = np.zeros(shp, bool)
        self.occ13[tuple((b13 - self.off13).T)] = True
        b9 = self.b["9"]
        self.Y9 = np.array([b9[:, 0].min() * 2 * BINS, (b9[:, 0].max() + 1) * 2 * BINS, b9[:, 1].min() * 2 * BINS,
                            (b9[:, 1].max() + 1) * 2 * BINS, -UNIT, 5 * UNIT // 8], np.int64)
        self.Y13 = np.array([b13[:, 0].min() * BINS, (b13[:, 0].max() + 1) * BINS, b13[:, 1].min() * BINS,
                             (b13[:, 1].max() + 1) * BINS, -UNIT, 5 * UNIT // 8], np.int64)

    def bin_boxes(self, lab):
        b = self.b[lab]
        return np.stack([b[:, 0] * BINS, (b[:, 0] + 1) * BINS, b[:, 1] * BINS, (b[:, 1] + 1) * BINS,
                         (b[:, 2] - 128) * BINS, (b[:, 2] - 127) * BINS], 1)

    def window_ok(self, B):
        lo, hi = self.win
        t0 = B[:, 4] / UNIT; t1 = B[:, 5] / UNIT
        wl = frac_to_I(lo); wh = frac_to_I(hi)
        a = (up(t1 + HP_HI) <= wh[0]) & (dn(t0 + HP_LO) >= wl[1])
        b = (t0 >= wl[1]) & (t1 <= wh[0])
        return a | b

    def good(self, B):
        Q = SqBox.from_int(B)
        if self.stage == "SA":
            return uB_range(Q, 3).lo >= frac_to_I(self.c13)[1]
        ok = uB_range(Q, 8).lo >= frac_to_I(self.umin)[1]
        if self.win is not None:
            ok &= self.window_ok(B)
        return ok

    def outside13(self, B):
        """closed box meets no closed bin of 13 (own index arithmetic, occupancy array)."""
        res = np.ones(len(B), bool)
        lo = np.stack([-((-B[:, 0]) // BINS) - 1, -((-B[:, 2]) // BINS) - 1, -((-B[:, 4]) // BINS) - 1 + 128], 1)
        hi = np.stack([B[:, 1] // BINS, B[:, 3] // BINS, B[:, 5] // BINS + 128], 1)
        lo = lo - self.off13; hi = hi - self.off13
        shp = np.array(self.occ13.shape)
        lo = np.maximum(lo, 0); hi = np.minimum(hi, shp - 1)
        for n in range(len(B)):
            if np.any(hi[n] < lo[n]):
                continue
            res[n] = not self.occ13[lo[n, 0]:hi[n, 0] + 1, lo[n, 1]:hi[n, 1] + 1, lo[n, 2]:hi[n, 2] + 1].any()
        return res

    def decide(self, X, Y, code):
        """vectorised: all rows share one code. returns bool array."""
        st = self.stage
        n = len(X)
        if code in NOT_ALLOWED.get(self.name, ()):
            return np.zeros(n, bool)
        if st == "S0":
            Q = SqBox.from_int(X)
            if code == 1:
                return rect_inside(Q)
            if code == 3:
                return left_of_wall(Q) | below_floor(Q)
            if code == 10:
                return overlap_v(Q, SqBox.core(6, self.delta, n))
            return np.zeros(n, bool)
        if code == 1:
            return self.good(X)
        if 10 <= code < 10 + len(self.obsX):
            return overlap_v(SqBox.from_int(X), SqBox.core(self.obsX[code - 10], self.delta, n))
        if 20 <= code < 20 + len(self.obsY):
            return overlap_v(SqBox.from_int(Y), SqBox.core(self.obsY[code - 20], self.delta, n))
        if code == 40:
            return overlap_v(SqBox.from_int(X), SqBox.from_int(Y))
        if st == "SA" and code == 32:
            return below_floor(SqBox.from_int(Y))
        if st == "SA" and code == 33:
            return rect_overlap(SqBox.from_int(Y))
        if st == "SB" and code == 31:
            return uB_range(SqBox.from_int(Y), 3).hi < frac_to_I(self.c13)[0]
        if st == "SB" and code == 30:
            return self.outside13(Y)
        return np.zeros(n, bool)


def bisect_rows(X, Y, pair, which):
    """split each row at the floor-midpoint of its widest coordinate among the coordinates the code depends on
    (which = 'X', 'Y' or 'XY'; positions weight 1, angles 0.7)."""
    Z = np.concatenate([X, Y], 1) if pair else X.copy()
    nd = Z.shape[1] // 2
    wid = (Z[:, 1::2] - Z[:, 0::2]).astype(np.float64)
    wt = np.array(([1, 1, 0.7] * 2)[:nd])
    mask = np.ones(nd)
    if pair and which == "X":
        mask[3:] = 0
    elif pair and which == "Y":
        mask[:3] = 0
    d = np.argmax(wid * wt * mask, 1)
    r = np.arange(len(Z))
    mid = (Z[r, 2 * d] + Z[r, 2 * d + 1]) // 2
    A = Z.copy(); B = Z.copy()
    A[r, 2 * d + 1] = mid; B[r, 2 * d] = mid
    ok = (Z[r, 2 * d + 1] - Z[r, 2 * d]) >= 2
    W = np.concatenate([A, B])
    if pair:
        return W[:, :6], W[:, 6:], ok
    return W, None, ok


def depends(code, stage):
    if stage == "S0" or code == 1 or 10 <= code < 20:
        return "X"
    if code == 40:
        return "XY"
    return "Y"


def verify_code(dom, X, Y, code, pair, maxdepth=20, chunk=50000, maxwork=60000000):
    """every row must satisfy the code, possibly after recursive bisection (depth <= maxdepth) along the
    coordinates the code depends on; processed depth-first in chunks to bound memory."""
    if code in NOT_ALLOWED.get(dom.name, ()):
        return False, 0
    which = depends(code, dom.stage)
    stack = [(X, Y, 0)]
    nbis = 0
    while stack:
        x, y, depth = stack.pop()
        if len(x) > chunk:
            stack.append((x[chunk:], y[chunk:] if pair else None, depth))
            x = x[:chunk]; y = y[:chunk] if pair else None
        ok = dom.decide(x, y, code)
        if ok.all():
            continue
        if depth >= maxdepth:
            return False, nbis
        fx, fy = x[~ok], (y[~ok] if pair else None)
        nbis += len(fx)
        if nbis > maxwork:
            return False, nbis
        fx, fy, splittable = bisect_rows(fx, fy, pair, which)
        if not np.all(splittable):
            return False, nbis
        stack.append((fx, fy, depth + 1))
    return True, nbis


# ------------------------------------------------------------ tiling
def bfs_tiling(boxes, root):
    """top-down BREADTH-first reconstruction: a node holding several leaves is split at the floor-midpoint of the
    LAST coordinate that no leaf crosses; a node holding one leaf must equal it.  (check1 uses the first coordinate,
    depth-first.)  Combined with the exact volume identity this proves that the leaves partition the root."""
    from collections import deque
    A = boxes[:, 0::2]; B = boxes[:, 1::2]
    lo0 = np.asarray(root[0::2], np.int64); hi0 = np.asarray(root[1::2], np.int64)
    if not (np.all(A >= lo0) and np.all(B <= hi0) and np.all(A < B)):
        return False, 0
    nd = len(lo0)
    q = deque([(np.arange(len(A)), lo0, hi0)])
    nodes = 0
    while q:
        idx, lo, hi = q.popleft()
        nodes += 1
        if len(idx) == 0:
            return False, nodes
        if len(idx) == 1:
            if not (np.array_equal(A[idx[0]], lo) and np.array_equal(B[idx[0]], hi)):
                return False, nodes
            continue
        for d in range(nd - 1, -1, -1):
            if hi[d] - lo[d] < 2:
                continue
            mid = (lo[d] + hi[d]) // 2
            left = B[idx, d] <= mid
            right = A[idx, d] >= mid
            if np.all(left | right):
                h1 = hi.copy(); h1[d] = mid
                l2 = lo.copy(); l2[d] = mid
                q.append((idx[left], lo, h1)); q.append((idx[right], l2, hi))
                break
        else:
            return False, nodes
    return True, nodes


def volume_ok(boxes, root):
    tot = 0
    for b in boxes.tolist():
        v = 1
        for d in range(len(b) // 2):
            v *= b[2 * d + 1] - b[2 * d]
        tot += v
    rv = 1
    for d in range(len(root) // 2):
        rv *= int(root[2 * d + 1]) - int(root[2 * d])
    return tot == rv


def main():
    path, name = sys.argv[1], sys.argv[2]
    t0 = time.process_time()
    dom = Dom(name)
    Z = np.load(path)
    out = {"cert": path, "name": name, "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    allok = True
    if str(Z["stage"]) != dom.stage:
        out["stage_mismatch"] = True; allok = False
    L = np.asarray(Z["leaves"], np.int64); C = np.asarray(Z["codes"], np.int64); R = np.asarray(Z["roots"], np.int64)
    pair = dom.stage != "S0"
    # roots: subset of the bins of X, superset of the bins that are not certainly good
    lab = {"S0": "2", "SA": "13", "SB": "4"}[dom.stage]
    BB = dom.bin_boxes(lab)
    rset = set(map(tuple, R.tolist())); bset = set(map(tuple, BB.tolist()))
    rok = rset <= bset and len(rset) == len(R)
    nonroot = np.array([tuple(b) not in rset for b in BB.tolist()], bool)
    if dom.stage == "S0":
        rok &= not nonroot.any()
    elif nonroot.any():
        rok &= bool(np.all(dom.good(BB[nonroot])))
    out["roots_ok"] = bool(rok); out["roots"] = int(len(R)); out["nonroot_good_bins"] = int(nonroot.sum())
    allok &= bool(rok)
    FAILFAST = "--failfast" in sys.argv
    if FAILFAST and not allok:
        out["exit"] = 1; out["failfast"] = "roots"; print(json.dumps(out)); sys.exit(1)
    Yroot = dom.Y9 if dom.stage == "SA" else (dom.Y13 if dom.stage == "SB" else None)
    # tiling
    rid = L[:, 0]
    tok = bool(rid.min() >= 0 and rid.max() < len(R))
    order = np.argsort(rid, kind="stable")
    starts = np.searchsorted(rid[order], np.arange(len(R) + 1))
    rounds = 0
    if tok:
        for k in range(len(R)):
            sel = order[starts[k]:starts[k + 1]]
            root = np.concatenate([R[k], Yroot]) if pair else R[k]
            bx = L[sel, 1:13] if pair else L[sel, 1:7]
            if len(sel) == 0 or not volume_ok(bx, root):
                tok = False; out["tiling_fail_root"] = k; break
            ok, r = bfs_tiling(bx, root)
            if not ok:
                tok = False; out["tiling_fail_root"] = k; break
            rounds += r
    out["tiling"] = tok; out["tiling_nodes"] = rounds
    allok &= tok
    if FAILFAST and not allok:
        out["exit"] = 1; out["failfast"] = "tiling"; print(json.dumps(out)); sys.exit(1)
    # decisions, grouped by code
    counts = {}; nbis = 0; bad = {}
    for code in np.unique(C):
        m = C == code
        X = L[m, 1:7]; Y = L[m, 7:13] if pair else None
        ok, nb = verify_code(dom, X, Y, int(code), pair)
        counts[str(int(code))] = int(m.sum()); nbis += nb
        if not ok:
            bad[str(int(code))] = True
    out["codes"] = counts; out["bisections"] = int(nbis); out["failed_codes"] = sorted(bad)
    allok &= not bad
    out["leaves"] = int(len(L)); out["verified"] = int(len(L)) if not bad else None
    out["cpu_s"] = round(time.process_time() - t0, 1)
    out["exit"] = 0 if allok else 1
    print(json.dumps(out))
    sys.exit(out["exit"])


if __name__ == "__main__":
    main()
