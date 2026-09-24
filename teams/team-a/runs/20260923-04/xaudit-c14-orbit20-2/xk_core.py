"""xk_core.py -- auditor's OWN exact kernel (xaudit-c14-orbit20-2) for the strengthened coupled relaxation
R14X+ of a constant hole structure (orbit si 20, holes {(1,1),(2,2)}).

Written from the definitions (C14X.md sec. 1-3, ORBIT20.md sec. 3, S2_REDERIVATION.txt) by the auditor.
It imports NOTHING from the producer (o20_verify.py, c14x/*) or from other auditors; standard library and
fractions.Fraction only.  The producer's code was READ to learn the row NAMES and the file format only.

Every row is first written as a geometric inequality in GE form  sum_j a_j z_j >= beta, where each a_j and
beta is an interval that contains the true value for every tilt of the tilt box; it is then converted
generically to centred LE form  sum_j (-a_j) delta_j <= hi(sum_j a_j zeta_j - beta).  A leaf is accepted iff
  max over the box of the combination  <  0,  i.e.  sum_i y_i rhs_i + sum_j max(|S_j^lo|,|S_j^hi|) hw_j < 0.
"""
from fractions import Fraction as F

V = F(11689, 2500)
S = F(3937, 4000)
D = V - 4 * S                    # 3693/5000
GAM = V - 4                      # 1689/2500
IOTA = (1 - S) / 2               # 63/8000
SIG0 = 1 - D / 64
EPS = F(1, 64)
HALF = F(1, 2)
# own enclosure of sqrt(2)
R2LO, R2HI = F(1414213562, 10 ** 9), F(1414213563, 10 ** 9)
assert R2LO * R2LO < 2 < R2HI * R2HI
MLO, MHI = F(1, 128), F(41422, 100000)
# MHI > sqrt2 - 1 = tan(pi/8):  (MHI+1)^2 > 2
assert (MHI + 1) ** 2 > 2
assert D == F(3693, 5000) and GAM == F(1689, 2500)


# ---------------------------------------------------------------- intervals as (lo, hi) pairs of Fractions
def P(x):
    x = F(x)
    return (x, x)


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def neg(x):
    return (-x[1], -x[0])


def sub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def mul(x, y):
    if x[0] == x[1]:
        k = x[0]
        return (k * y[0], k * y[1]) if k >= 0 else (k * y[1], k * y[0])
    if y[0] == y[1]:
        k = y[0]
        return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])
    p = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(p), max(p))


def scal(k, x):
    k = F(k)
    return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])


def absv(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return (-x[1], -x[0])
    return (F(0), max(-x[0], x[1]))


def mag(x):
    return max(abs(x[0]), abs(x[1]))


def dot(n, p):
    return add(mul(n[0], p[0]), mul(n[1], p[1]))


# ---------------------------------------------------------------- structure (holes -> core boxes, components)
def line_bounds(occ, axis, wplus):
    """bounds [lo, hi] of the core corner coordinate along `axis` (p for axis 0, q for axis 1).
    Fix: [k s, k s + d]; W1: [iota, V - s - iota]; W2 chains sigma0 between occupied cells of the same line
    (row for axis 0, column for axis 1); Lemma W+ (if wplus): walls >= #before, <= V - s - #after, gaps
    >= s + #between.  Longest paths computed by ONE forward and ONE backward sweep per line (DAG in order)."""
    lo, hi = {}, {}
    lines = {}
    for c in occ:
        lines.setdefault(c[1 - axis], []).append(c)
    for key, cells in lines.items():
        cells.sort(key=lambda c: c[axis])
        n = len(cells)
        base_lo = [max(c[axis] * S, IOTA) for c in cells]
        base_hi = [min(c[axis] * S + D, V - S - IOTA) for c in cells]
        if wplus:
            base_lo = [max(b, F(i)) for i, b in enumerate(base_lo)]
            base_hi = [min(b, V - S - (n - 1 - i)) for i, b in enumerate(base_hi)]

        def gap(i, j):
            g = SIG0
            if wplus:
                g = max(g, S + (j - i - 1))
            return g
        L = list(base_lo)
        for j in range(n):
            for i in range(j):
                L[j] = max(L[j], L[i] + gap(i, j))
        H = list(base_hi)
        for i in range(n - 1, -1, -1):
            for j in range(i + 1, n):
                H[i] = min(H[i], H[j] - gap(i, j))
        for i, c in enumerate(cells):
            assert L[i] <= H[i], ("infeasible bounds", c)
            lo[c], hi[c] = L[i], H[i]
    return lo, hi


def open_cover4(intervals):
    """{x in (0,V): #{I: x in I} >= 4} for open intervals I, as a list of maximal open intervals."""
    pts = sorted(set([F(0), V] + [e for I in intervals for e in I if 0 <= e <= V]))

    def cnt(x):
        return sum(1 for (a, b) in intervals if a < x < b)
    res = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= 4:
            if res and res[-1][1] == a and cnt(a) >= 4:
                res[-1] = (res[-1][0], b)
            else:
                res.append((a, b))
    return res


class Structure:
    def __init__(self, holes, wplus):
        self.holes = sorted(tuple(h) for h in holes)
        self.occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in self.holes]
        self.keys = sorted(f"{k}{l}" for (k, l) in self.occ)
        # components from plain W14 bounds (Fix, W1, W2 only)
        self.X4, self.live = {}, {}
        for axis in (0, 1):
            lo, hi = line_bounds(self.occ, axis, False)
            op = open_cover4([(hi[c], lo[c] + S) for c in self.occ])
            self.X4[axis] = op
            comps, cur = [], F(0)
            for a, b in op:
                comps.append((cur, a))
                cur = b
            comps.append((cur, V))
            live = []
            for a, b in comps:
                if b - a < R2LO - GAM:          # certainly shorter than sqrt2 - gamma <= f: dead
                    continue
                live.append((a, b))
            self.live[axis] = live
        bx = line_bounds(self.occ, 0, wplus)
        by = line_bounds(self.occ, 1, wplus)
        # core CENTRE boxes: key -> (Xlo, Xhi, Ylo, Yhi)
        self.cbox = {f"{k}{l}": (bx[0][(k, l)] + S / 2, bx[1][(k, l)] + S / 2, by[0][(k, l)] + S / 2, by[1][(k, l)] + S / 2)
                     for (k, l) in self.occ}
        self.holebands = {axis: sorted(set(h[axis] for h in self.holes)) for axis in (0, 1)}


# ---------------------------------------------------------------- tilt enclosures
def _c(m):
    return (1 - m * m) / (1 + m * m)


def _a(m):
    return 2 * m / (1 + m * m)


class Tilt:
    def __init__(self, m0, m1, sg):
        m0, m1 = F(m0), F(m1)
        assert 0 < m0 <= m1 <= MHI < 1 and sg in (1, -1)
        self.sg = sg
        self.c = (_c(m1), _c(m0))                  # cos t decreasing in m on [0,1]
        self.a = (_a(m0), _a(m1))                  # sin t increasing in m on [0,1]
        w0, w1 = _c(m0) + _a(m0), _c(m1) + _a(m1)
        wlo = min(w0, w1)                          # w unimodal, max sqrt2 at m = sqrt2 - 1
        if (m1 + 1) ** 2 <= 2:
            whi = w1
        elif (m0 + 1) ** 2 >= 2:
            whi = w0
        else:
            whi = R2HI
        self.w = (wlo, whi)
        fw = lambda w: w - GAM * (w * w - 1)       # decreasing in w on [1, sqrt2+]
        self.f = (fw(whi), fw(wlo))
        sa = self.a if sg > 0 else neg(self.a)
        self.u = (self.c, sa)                      # (cos(sg t), sin(sg t))
        self.v = (neg(sa), self.c)
        self.mu = (neg(self.u[0]), neg(self.u[1]))
        self.mv = (neg(self.v[0]), neg(self.v[1]))
        # Lemma S2: W = w_lo (1 - eps^2/2) - |c - a|_hi eps
        self.W = wlo * (1 - EPS * EPS / 2) - mag(sub(self.c, self.a)) * EPS
        # extreme-vertex normals (outward), derived by hand for 0 < t < pi/2:
        # sg=+1: u=(c,a) v=(-a,c) -u=(-c,-a) -v=(a,-c);  sg=-1: u=(c,-a) v=(a,c) -u=(-c,a) -v=(-a,-c)
        if sg > 0:
            self.ext = {"L": (self.mu, self.v), "R": (self.mv, self.u), "B": (self.mu, self.mv), "T": (self.v, self.u)}
        else:
            self.ext = {"L": (self.mv, self.mu), "R": (self.u, self.v), "B": (self.mv, self.u), "T": (self.mu, self.v)}
        # sanity: signs of the chosen normals (strict because a, c > 0 on the box)
        for side, (nlo, nhi) in self.ext.items():
            ax, o = (0, 1) if side in "LR" else (1, 0)
            want = -1 if side in "LB" else 1
            for n in (nlo, nhi):
                assert (n[ax][0] > 0) if want > 0 else (n[ax][1] < 0)
            assert nlo[o][1] < 0 < nhi[o][0]
