"""Exact core for the B-LP family (stdlib only, fractions.Fraction).

Conventions (see DERIVATION.tex):
  square i:  Q_i = a_i + R(theta_i) [-1/2,1/2]^2,  e1(theta)=(c,s), e2=(-s,c).
  rational rotations: t = tan(theta/2) in Q gives c=(1-t^2)/(1+t^2), s=2t/(1+t^2).
  w(theta) = |c|+|s|;  tau_ij = (1 + |cos D| + |sin D|)/2, D = theta_j - theta_i.
  branch (owner, k, sigma):  sigma * <e_k(theta_owner), a_j - a_i> >= tau_ij.
  walls: w_i/2 <= x_i <= L - w_i/2, same for y.

Everything certified uses Fraction; no floats appear in any decision here.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)


# ---------------------------------------------------------------- rotations
def pyth(t):
    t = Fr(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def e_vec(c, s, k):
    return (c, s) if k == 1 else (-s, c)


def width(c, s):
    return abs(c) + abs(s)


def tau(ci, si, cj, sj):
    cd = ci * cj + si * sj          # cos(theta_j - theta_i)
    sd = ci * sj - si * cj          # sin(theta_j - theta_i)
    return (1 + abs(cd) + abs(sd)) / 2


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def branches(ci, si, cj, sj):
    """The 8 signed branches of pair (i,j): (owner, k, sigma, normal)."""
    out = []
    for owner, (c, s) in (("i", (ci, si)), ("j", (cj, sj))):
        for k in (1, 2):
            n = e_vec(c, s, k)
            for sg in (1, -1):
                out.append((owner, k, sg, (sg * n[0], sg * n[1])))
    return out


def satisfied_branches(ai, ci, si, aj, cj, sj):
    d = (aj[0] - ai[0], aj[1] - ai[1])
    T = tau(ci, si, cj, sj)
    return [(o, k, sg) for (o, k, sg, n) in branches(ci, si, cj, sj) if dot(n, d) >= T]


def contained(a, c, s, L):
    h = width(c, s) / 2
    return h <= a[0] <= L - h and h <= a[1] <= L - h


def vertices(a, c, s):
    out = []
    for (u, v) in ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)),
                   (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2))):
        out.append((a[0] + c * u - s * v, a[1] + s * u + c * v))
    return out  # counter-clockwise


# ------------------------------------------- independent overlap test (clip)
def _clip(poly, p, q):
    """Keep the part of convex polygon `poly` left of directed line p->q."""
    def side(x):
        return (q[0] - p[0]) * (x[1] - p[1]) - (q[1] - p[1]) * (x[0] - p[0])
    out = []
    n = len(poly)
    for idx in range(n):
        A, B = poly[idx], poly[(idx + 1) % n]
        sA, sB = side(A), side(B)
        if sA >= 0:
            out.append(A)
        if (sA > 0 and sB < 0) or (sA < 0 and sB > 0):
            lam = sA / (sA - sB)
            out.append((A[0] + lam * (B[0] - A[0]), A[1] + lam * (B[1] - A[1])))
    return out


def area(poly):
    n = len(poly)
    if n < 3:
        return Fr(0)
    return sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1]
               for i in range(n)) / 2


def interiors_intersect(P, Q):
    """Exact: convex polygons (ccw) have intersecting interiors iff the
    intersection polygon has positive area."""
    R = list(P)
    n = len(Q)
    for idx in range(n):
        R = _clip(R, Q[idx], Q[(idx + 1) % n])
        if not R:
            return False
    return area(R) > 0


# ------------------------------------------------------ intervals (Fraction)
class I:
    """Closed interval [lo, hi] with Fraction endpoints; outward-exact ops."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        lo = Fr(lo)
        hi = lo if hi is None else Fr(hi)
        assert lo <= hi
        self.lo, self.hi = lo, hi

    def __add__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return I(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, I) else I(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return I(min(p), max(p))
    __rmul__ = __mul__

    def absv(self):
        if self.lo >= 0:
            return I(self.lo, self.hi)
        if self.hi <= 0:
            return I(-self.hi, -self.lo)
        return I(0, max(-self.lo, self.hi))

    def __repr__(self):
        return "[%s, %s]" % (self.lo, self.hi)


def cs_interval(t_lo, t_hi):
    """Exact enclosures of cos(theta), sin(theta) for tan(theta/2) in [t_lo,t_hi],
    -1 <= t_lo <= t_hi <= 1.  On t in [-1,1]: s(t)=2t/(1+t^2) is increasing;
    c(t)=(1-t^2)/(1+t^2) increases on [-1,0] and decreases on [0,1]."""
    t_lo, t_hi = Fr(t_lo), Fr(t_hi)
    assert -1 <= t_lo <= t_hi <= 1
    c_lo_, s_lo_ = pyth(t_lo)
    c_hi_, s_hi_ = pyth(t_hi)
    S = I(s_lo_, s_hi_)
    if t_lo >= 0:
        C = I(c_hi_, c_lo_)
    elif t_hi <= 0:
        C = I(c_lo_, c_hi_)
    else:
        C = I(min(c_lo_, c_hi_), Fr(1))
    return C, S


# ------------------------------------------------ exact Farkas via simplex
def farkas(A, b):
    """Decide the system A a >= b (a free, rows of A are lists of Fractions).

    Returns y (list of Fractions, y>=0, A^T y = 0, b^T y = 1) if the system is
    infeasible, else None (then the system is feasible by Farkas' lemma).
    Phase-I simplex with Bland's rule on  M y = r, y >= 0, where
    M = [A^T ; b^T], r = (0,...,0,1); artificials on every row."""
    m = len(A)
    n = len(A[0]) if m else 0
    rows = n + 1
    # tableau: rows x (m + rows + 1)
    T = []
    for r_ in range(rows):
        if r_ < n:
            row = [Fr(A[k][r_]) for k in range(m)]
            rhs = Fr(0)
        else:
            row = [Fr(b[k]) for k in range(m)]
            rhs = Fr(1)
        art = [Fr(0)] * rows
        art[r_] = Fr(1)
        T.append(row + art + [rhs])
    basis = [m + r_ for r_ in range(rows)]
    ncol = m + rows
    # objective: minimise sum of artificials -> reduced costs
    obj = [Fr(0)] * (ncol + 1)
    for r_ in range(rows):
        for c_ in range(ncol + 1):
            obj[c_] -= T[r_][c_]
    for r_ in range(rows):
        obj[m + r_] += 1  # artificial cost 1, minus row sums -> 0 for basics
    while True:
        enter = None
        for c_ in range(ncol):
            if obj[c_] < 0:
                enter = c_
                break
        if enter is None:
            break
        best, leave = None, None
        for r_ in range(rows):
            if T[r_][enter] > 0:
                ratio = T[r_][-1] / T[r_][enter]
                if best is None or ratio < best or (ratio == best and basis[r_] < basis[leave]):
                    best, leave = ratio, r_
        if leave is None:
            raise RuntimeError("unbounded phase I (impossible)")
        piv = T[leave][enter]
        T[leave] = [x / piv for x in T[leave]]
        for r_ in range(rows):
            if r_ != leave and T[r_][enter] != 0:
                f = T[r_][enter]
                T[r_] = [x - f * y for x, y in zip(T[r_], T[leave])]
        if obj[enter] != 0:
            f = obj[enter]
            obj = [x - f * y for x, y in zip(obj, T[leave])]
        basis[leave] = enter
    if -obj[-1] != 0:          # phase-I optimum = -obj[-1] > 0: no certificate
        return None
    y = [Fr(0)] * m
    for r_ in range(rows):
        if basis[r_] < m:
            y[basis[r_]] = T[r_][-1]
    return y


def verify_farkas(A, b, y):
    """Independent exact check of a Farkas certificate."""
    if len(y) != len(A):
        return False
    if any(v < 0 for v in y):
        return False
    n = len(A[0])
    for col in range(n):
        if sum(y[k] * A[k][col] for k in range(len(A))) != 0:
            return False
    return sum(y[k] * b[k] for k in range(len(A))) > 0


# --------------------------------------------- LP rows for fixed angles
def build_rows(n_sq, cs_list, pairs, L, walls_for=None):
    """Rows of the fixed-angle, fixed-branch system A a >= b.
    variables: a = (x_0, y_0, x_1, y_1, ...).
    pairs: list of (i, j, owner, k, sigma) with owner in {'i','j'}.
    Returns (A, b, labels)."""
    A, b, lab = [], [], []
    nv = 2 * n_sq
    wf = range(n_sq) if walls_for is None else walls_for
    for i in wf:
        c, s = cs_list[i]
        h = width(c, s) / 2
        for coord in (0, 1):
            row = [Fr(0)] * nv
            row[2 * i + coord] = Fr(1)
            A.append(row); b.append(h); lab.append(("wall-lo", i, coord))
            row = [Fr(0)] * nv
            row[2 * i + coord] = Fr(-1)
            A.append(row); b.append(h - L); lab.append(("wall-hi", i, coord))
    for (i, j, owner, k, sg) in pairs:
        ci, si = cs_list[i]
        cj, sj = cs_list[j]
        c, s = (ci, si) if owner == "i" else (cj, sj)
        nvec = e_vec(c, s, k)
        row = [Fr(0)] * nv
        row[2 * j] += sg * nvec[0]; row[2 * j + 1] += sg * nvec[1]
        row[2 * i] -= sg * nvec[0]; row[2 * i + 1] -= sg * nvec[1]
        A.append(row); b.append(tau(ci, si, cj, sj)); lab.append(("pair", i, j, owner, k, sg))
    return A, b, lab
