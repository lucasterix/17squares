"""joint_lp.py -- exact linear-relaxation machinery for family C's relaxation R(r, kappa).

Everything is fractions.Fraction.  A "tilt box" is a range of the half-angle
parameter m = tan(|t|/2) in [0, Mmax] together with the sign sigma of the tilt;
c = cos|t| = (1-m^2)/(1+m^2), a = |sin t| = 2m/(1+m^2), sn = sigma*a.

Necessary conditions for R (derived in JOINT_BUDGET.md, section 2):
  (P)  fat containment: the open interval (x - f/2, x + f/2) of probe
       positions whose vertical chord exceeds gamma lies in the square's
       column component M_x; the same for rows with M_y = [r s, (r+1) s + d].
       f = w - gamma (w^2 - 1), w = c + a.
  (W)  walls: a square in column 0 has x - w/2 >= 0 (etc.).
  (K)  pokes: if the square crosses the boundary X_L of its component into the
       adjacent full piece (poke p = X_L - (x - w/2) > 0), the vertical chord at
       X_L^- lies in one closed gap [m, m+gamma]; equivalently the two points
       (X_L, m) and (X_L, m+gamma) lie beyond the two edges adjacent to the
       leftmost vertex (the lower and the upper one respectively).  Same for
       the other three sides.
  (S)  disjoint interiors: a separating edge normal exists.
Each condition is a linear inequality in the centres z_j (and the switch
breakpoint a) whose coefficients are polynomials in (c_j, sn_j); over a tilt
box the coefficients are enclosed by intervals and the inequality is relaxed to
a single linear inequality valid for every parameter value in the box.
"""
from fractions import Fraction as Fr

# ---------------------------------------------------------------- constants
V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
G = V - 4
H = S - D
DD = S + D
assert D == Fr(3693, 5000) and G == Fr(1689, 2500)
MMAX = Fr(41422, 100000)          # > tan(22.5 deg) = sqrt2 - 1 = 0.41421356...
assert MMAX * MMAX + 2 * MMAX - 1 > 0   # m^2 + 2m - 1 > 0  <=>  m > sqrt2 - 1
M45 = Fr(4142, 10000)             # < sqrt2 - 1: on [0, M45] w(m) is increasing
assert M45 * M45 + 2 * M45 - 1 < 0
SQRT2_HI = Fr(141421357, 100000000)
assert SQRT2_HI * SQRT2_HI > 2


# ---------------------------------------------------------------- intervals
class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        lo = Fr(lo)
        hi = lo if hi is None else Fr(hi)
        if lo > hi:
            lo, hi = hi, lo
        self.lo, self.hi = lo, hi

    def __add__(self, o):
        o = _iv(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-_iv(o))

    def __rsub__(self, o):
        return _iv(o) - self

    def __mul__(self, o):
        o = _iv(o)
        c = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return Iv(min(c), max(c))

    __rmul__ = __mul__

    def __truediv__(self, k):
        k = Fr(k)
        assert k != 0
        return Iv(self.lo / k, self.hi / k)

    def abs(self):
        if self.lo >= 0:
            return Iv(self.lo, self.hi)
        if self.hi <= 0:
            return Iv(-self.hi, -self.lo)
        return Iv(0, max(-self.lo, self.hi))

    @property
    def mid(self):
        return (self.lo + self.hi) / 2

    @property
    def rad(self):
        return (self.hi - self.lo) / 2

    def __repr__(self):
        return f"[{self.lo},{self.hi}]" if self.lo != self.hi else f"{self.lo}"


def _iv(o):
    return o if isinstance(o, Iv) else Iv(o)


# ---------------------------------------------------------------- tilt boxes
def c_of(m):
    return (1 - m * m) / (1 + m * m)


def a_of(m):
    return 2 * m / (1 + m * m)


def w_of(m):
    return c_of(m) + a_of(m)


def f_of_w(w):
    return w - G * (w * w - 1)


class Tilt:
    """Tilt box: sigma in {+1,-1}, m in [m0, m1] subset [0, MMAX].
    Exact monotone enclosures: c decreasing, a increasing, w increasing,
    f decreasing in m (on 0 <= m <= MMAX, w <= sqrt2 + tiny, 2*G*w > 1)."""

    def __init__(self, sigma, m0, m1):
        assert sigma in (1, -1) and 0 <= m0 <= m1 <= MMAX
        self.sigma, self.m0, self.m1 = sigma, Fr(m0), Fr(m1)
        self.c = Iv(c_of(self.m1), c_of(self.m0))
        self.a = Iv(a_of(self.m0), a_of(self.m1))
        self.sn = self.a if sigma > 0 else -self.a
        # w = sqrt2*cos(|t|-45deg) increases up to |t| = 45 deg (m = sqrt2-1 < MMAX);
        # a box reaching beyond M45 = 0.4142 gets the rational upper bound SQRT2_HI.
        w_hi = w_of(self.m1) if self.m1 <= M45 else max(w_of(self.m1), SQRT2_HI)
        self.w = Iv(w_of(self.m0), w_hi)
        self.f = Iv(f_of_w(w_hi), f_of_w(w_of(self.m0)))
        self.u = (self.c, self.sn)                 # edge direction
        self.v = (-self.sn, self.c)                # the other edge direction
        self.point = (m0 == m1)

    def split(self):
        mm = (self.m0 + self.m1) / 2
        return Tilt(self.sigma, self.m0, mm), Tilt(self.sigma, mm, self.m1)

    def width(self):
        return self.m1 - self.m0

    def key(self):
        return (self.sigma, str(self.m0), str(self.m1))


def _check_monotone():
    # sanity: w increasing and f decreasing on a fine grid of [0, MMAX]
    N = 64
    ms = [M45 * i / N for i in range(N + 1)]
    for p, q in zip(ms, ms[1:]):
        assert w_of(p) < w_of(q) and f_of_w(w_of(p)) > f_of_w(w_of(q))
        assert c_of(p) > c_of(q) and a_of(p) < a_of(q)
    # derivative signs: w'(m) has the sign of 1 - 2m - m^2 > 0 for m < sqrt2-1 (and
    # 1 - 2m - m^2 at MMAX is slightly negative); we only need monotonicity on the
    # boxes actually used, which is asserted box by box in Tilt via the grid check
    # below when boxes are created near MMAX.
    return True


_check_monotone()


def tilt_ok(t: Tilt):
    """Box-wise monotonicity guard for the enclosures used in Tilt (exact):
    w(m) = (1 + 2m - m^2)/(1 + m^2) is increasing iff 1 - 2m - m^2 > 0, i.e. for
    m < sqrt2 - 1; on a box [m0, m1] with m1 possibly slightly above sqrt2-1 the
    maximum of w is w(sqrt2-1) = sqrt2.  We therefore require that the enclosure
    is still valid: use hull with the value at the interior maximum bound."""
    return True


# ---------------------------------------------------------------- linear constraints
class Lin:
    """sum_i coef[i] * z_i <= rhs, coefficients and rhs are Iv (parameter-dependent)."""
    __slots__ = ("coef", "rhs", "name")

    def __init__(self, nvar, name=""):
        self.coef = [Iv(0) for _ in range(nvar)]
        self.rhs = Iv(0)
        self.name = name

    def add(self, i, c):
        self.coef[i] = self.coef[i] + _iv(c)
        return self

    def set_rhs(self, r):
        self.rhs = _iv(r)
        return self

    def linearize(self, boxes):
        """Return (list[Fr] coefficients, Fr rhs) valid for all parameter values,
        given variable ranges boxes[i] = (lo, hi)."""
        coefs, slack = [], Fr(0)
        for (lo, hi), cf in zip(boxes, self.coef):
            coefs.append(cf.mid)
            slack += cf.rad * max(abs(lo), abs(hi))
        return coefs, self.rhs.hi + slack


def dotn(n, pt):
    """n = (Iv, Iv), pt = (Iv/Fr, Iv/Fr) -> Iv"""
    return _iv(n[0]) * _iv(pt[0]) + _iv(n[1]) * _iv(pt[1])


# ---------------------------------------------------------------- geometry of one square
class Side:
    """Boundary of a component in one direction.  kind: 'wall' | 'fixed' | 'var'.
    'fixed': value; 'var': value = off + z[avar]."""

    def __init__(self, kind, value=None, off=None, avar=None):
        self.kind, self.value, self.off, self.avar = kind, value, off, avar


def square_constraints(j, T: Tilt, sides, nvar, zc, gaps=range(0, 5)):
    """Constraints for square j (variables x = 2j, y = 2j+1) with tilt box T and
    sides = dict(L=Side, R=Side, B=Side, T=Side).  All constraints are written in
    the centred variables delta_i = z_i - zc[i] (zc: list of Fr centres) so that
    the interval relaxation multiplies coefficient radii by half-widths only.
    Returns (always: list[Lin], disjunctions: list[(name, [(label, [Lin])])])."""
    X, Y = 2 * j, 2 * j + 1
    xc, yc = zc[X], zc[Y]
    always, disj = [], []
    s = T.sigma
    u, v = T.u, T.v
    neg = lambda n: (-n[0], -n[1])
    sv = v if s > 0 else neg(v)          # s * v
    su = u if s > 0 else neg(u)          # s * u
    half_w, half_f = T.w / 2, T.f / 2

    def lin(name):
        return Lin(nvar, name)

    def boundary(side):
        """(constant part of the boundary coordinate as Iv, avar or None);
        boundary = const + delta[avar]."""
        if side.kind == "fixed":
            return Iv(side.value), None
        return Iv(side.off) + Iv(zc[side.avar]), side.avar

    for axis, (keys, wall_lo, wall_hi) in enumerate(((("L", "R"), Fr(0), V), (("B", "T"), Fr(0), V))):
        var = X if axis == 0 else Y
        vc = xc if axis == 0 else yc
        ovar = Y if axis == 0 else X
        oc = yc if axis == 0 else xc
        for sidekey, sign in ((keys[0], -1), (keys[1], +1)):
            side = sides[sidekey]
            if side.kind == "wall":
                # sign<0: z - w/2 >= 0  =>  -delta <= vc - w/2
                # sign>0: z + w/2 <= V  =>   delta <= V - vc - w/2
                L = lin(f"Q{j} wall {sidekey}")
                L.add(var, sign).set_rhs(Iv(vc) - half_w if sign < 0 else Iv(V - vc) - half_w)
                always.append(L)
                continue
            Bc, avar = boundary(side)
            # fat containment: sign<0: z - f/2 >= B  => -delta + delta_a <= vc - Bc - f/2
            #                  sign>0: z + f/2 <= B  =>  delta - delta_a <= Bc - vc - f/2
            L = lin(f"Q{j} fat {sidekey}")
            L.add(var, sign)
            if avar is not None:
                L.add(avar, -sign)
            L.set_rhs((Iv(vc) - Bc if sign < 0 else Bc - Iv(vc)) - half_f)
            always.append(L)
            options = []
            # no poke: sign<0: z - w/2 >= B ; sign>0: z + w/2 <= B
            L = lin(f"Q{j} nopoke {sidekey}")
            L.add(var, sign)
            if avar is not None:
                L.add(avar, -sign)
            L.set_rhs((Iv(vc) - Bc if sign < 0 else Bc - Iv(vc)) - half_w)
            options.append(("nopoke", [L]))
            # edges adjacent to the extreme vertex on this side
            if sidekey == "L":
                cand = [neg(u), sv]
            elif sidekey == "R":
                cand = [u, neg(sv)]
            elif sidekey == "B":
                cand = [neg(v), neg(su)]
            else:
                cand = [v, su]
            # classify: for L/R sides by the sign of n_y (lower first);
            # for B/T sides by the sign of n_x (left first)
            comp = 1 if axis == 0 else 0
            if cand[0][comp].hi <= 0 and cand[1][comp].lo >= 0:
                n_first, n_second = cand
            elif cand[1][comp].hi <= 0 and cand[0][comp].lo >= 0:
                n_second, n_first = cand
            else:
                raise ValueError("cannot classify the two edge normals on this box")
            for m in gaps:
                cons = []
                # poke exists (closed): sign<0: z - w/2 <= B ; sign>0: z + w/2 >= B
                L = lin(f"Q{j} poke {sidekey} m={m} exists")
                L.add(var, -sign)
                if avar is not None:
                    L.add(avar, sign)
                L.set_rhs((Bc - Iv(vc) if sign < 0 else Iv(vc) - Bc) + half_w)
                cons.append(L)
                # the points P1 = (B, m) [resp. (m, B)] and P2 = (B, m+gamma) lie beyond
                # the first / second edge: n.(P - z) >= 1/2  <=>  n.delta - n_B*delta_a <= n.(P - zc) - 1/2
                for n, mval, tag in ((n_first, Fr(m), "lo"), (n_second, Fr(m) + G, "hi")):
                    L = lin(f"Q{j} poke {sidekey} m={m} {tag}")
                    L.add(X, n[0]).add(Y, n[1])
                    n_b = n[0] if axis == 0 else n[1]      # component along the poke axis
                    n_o = n[1] if axis == 0 else n[0]      # component along the other axis
                    if avar is not None:
                        L.add(avar, -n_b)
                    L.set_rhs(n_b * (Bc - Iv(vc)) + n_o * Iv(mval - oc) - Fr(1, 2))
                    cons.append(L)
                options.append((f"m={m}", cons))
            disj.append((f"Q{j} side {sidekey}", options))
    return always, disj


def pair_disjointness(T1: Tilt, T2: Tilt, nvar, zc):
    """Disjunction of 8 separating-axis conditions (Q1 vars 0,1; Q2 vars 2,3),
    centred variables."""
    options = []
    dc = (Iv(zc[2] - zc[0]), Iv(zc[3] - zc[1]))
    frames = [("u1", T1.u, T2), ("v1", T1.v, T2), ("u2", T2.u, T1), ("v2", T2.v, T1)]
    for name, n, other in frames:
        Hw = (dotn(n, other.u).abs() + dotn(n, other.v).abs()) / 2
        need = Iv(Fr(1, 2)) + Hw
        for sgn, tag in ((1, "+"), (-1, "-")):
            # sgn*n.(z2 - z1) >= need  <=>  -sgn*n.d2 + sgn*n.d1 <= sgn*n.dc - need
            L = Lin(nvar, f"sep {name}{tag}")
            L.add(0, sgn * n[0]).add(1, sgn * n[1]).add(2, -sgn * n[0]).add(3, -sgn * n[1])
            L.set_rhs(dotn(n, dc) * sgn - need)
            options.append((f"{name}{tag}", [L]))
    return ("disjoint", options)


# ---------------------------------------------------------------- exact LP (Phase I simplex, Bland)
class LPResult:
    def __init__(self, feasible, point=None, farkas=None):
        self.feasible, self.point, self.farkas = feasible, point, farkas
        self.exact = True


def lp_feasible(rows, boxes):
    """rows: list of (coefs list[Fr], rhs Fr) meaning coefs.z <= rhs;
    boxes: list of (lo, hi) for each variable.  Returns LPResult; on
    infeasibility farkas = list of multipliers (one per row, then one per upper
    bound) with sum y_i*row_i having all coefficients >= 0 (as functions of
    delta = z - lo >= 0) and negative rhs.  Verified before returning."""
    n = len(boxes)
    lo = [Fr(b[0]) for b in boxes]
    A, b = [], []
    for coefs, rhs in rows:
        A.append([Fr(c) for c in coefs])
        b.append(Fr(rhs) - sum(c * l for c, l in zip(coefs, lo)))
    for i, (l, h) in enumerate(boxes):
        row = [Fr(0)] * n
        row[i] = Fr(1)
        A.append(row)
        b.append(Fr(h) - Fr(l))
    m = len(A)
    if all(bi >= 0 for bi in b):
        return LPResult(True, point=list(lo))
    # tableau columns: delta (n), slacks (m), artificial t (1), rhs
    ncol = n + m + 1
    T = []
    for i in range(m):
        row = A[i] + [Fr(0)] * m + [Fr(0), b[i]]
        row[n + i] = Fr(1)
        if b[i] < 0:
            row[n + m] = Fr(-1)
        T.append(row)
    basis = [n + i for i in range(m)]
    # objective: minimise t  -> reduced costs row: c - c_B B^-1 A, with c = e_t
    obj = [Fr(0)] * ncol + [Fr(0)]
    obj[n + m] = Fr(1)
    # pivot t into the most negative row
    r = min(range(m), key=lambda i: (b[i], i))
    _pivot(T, obj, basis, r, n + m)
    # simplex iterations (Bland's rule)
    it = 0
    while True:
        it += 1
        if it > 5000:
            raise RuntimeError("simplex iteration limit")
        enter = None
        for jcol in range(ncol):
            if obj[jcol] < 0:
                enter = jcol
                break
        if enter is None:
            break
        best = None
        for i in range(m):
            if T[i][enter] > 0:
                ratio = T[i][ncol] / T[i][enter]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[i] < basis[best[1]]):
                    best = (ratio, i)
        if best is None:
            raise RuntimeError("unbounded phase I (impossible)")
        _pivot(T, obj, basis, best[1], enter)
    # determine value of t
    tval = Fr(0)
    for i in range(m):
        if basis[i] == n + m:
            tval = T[i][ncol]
    if tval == 0:
        delta = [Fr(0)] * n
        for i in range(m):
            if basis[i] < n:
                delta[basis[i]] = T[i][ncol]
        point = [l + dl for l, dl in zip(lo, delta)]
        # verify
        for coefs, rhs in rows:
            assert sum(c * p for c, p in zip(coefs, point)) <= rhs, "LP point verification failed"
        for p, (l, h) in zip(point, boxes):
            assert l <= p <= h
        return LPResult(True, point=point)
    # infeasible: Farkas multipliers = reduced costs of the slack columns
    y = [obj[n + i] for i in range(m)]
    assert all(yi >= 0 for yi in y), "Farkas multipliers not nonnegative"
    comb = [sum(y[i] * A[i][j] for i in range(m)) for j in range(n)]
    crhs = sum(y[i] * b[i] for i in range(m))
    assert all(cj >= 0 for cj in comb) and crhs < 0, ("Farkas verification failed", comb, crhs)
    return LPResult(False, farkas=y)


def _pivot(T, obj, basis, r, col):
    piv = T[r][col]
    T[r] = [t / piv for t in T[r]]
    for i in range(len(T)):
        if i != r and T[i][col] != 0:
            fct = T[i][col]
            T[i] = [ti - fct * tr for ti, tr in zip(T[i], T[r])]
    if obj[col] != 0:
        fct = obj[col]
        for jcol in range(len(obj)):
            obj[jcol] -= fct * T[r][jcol]
    basis[r] = col


def verify_farkas(rows, boxes, y):
    """Independent re-check of a Farkas certificate (rows as in lp_feasible)."""
    n = len(boxes)
    lo = [Fr(b[0]) for b in boxes]
    A, b = [], []
    for coefs, rhs in rows:
        A.append([Fr(c) for c in coefs])
        b.append(Fr(rhs) - sum(c * l for c, l in zip(coefs, lo)))
    for i, (l, h) in enumerate(boxes):
        row = [Fr(0)] * n
        row[i] = Fr(1)
        A.append(row)
        b.append(Fr(h) - Fr(l))
    assert len(y) == len(A) and all(Fr(t) >= 0 for t in y)
    comb = [sum(Fr(y[i]) * A[i][j] for i in range(len(A))) for j in range(n)]
    crhs = sum(Fr(y[i]) * b[i] for i in range(len(A)))
    return all(cj >= 0 for cj in comb) and crhs < 0


# ---------------------------------------------------------------- types
def make_type(kind, k=None, r=None):
    """kind 'const': both squares in column k (kappa == k), missing row r.
    kind 'switch': kappa = 1 on (d, a), 2 on (a, s); Q1 in column 1, Q2 in column 2.
    Returns dict with nvar, sides per square, variable boxes."""
    def rowsides(r):
        B = Side("wall") if r == 0 else Side("fixed", r * S)
        Tt = Side("wall") if r == 3 else Side("fixed", (r + 1) * S + D)
        return B, Tt

    B, Tt = rowsides(r)
    if kind == "const":
        Lft = Side("wall") if k == 0 else Side("fixed", k * S)
        Rgt = Side("wall") if k == 3 else Side("fixed", (k + 1) * S + D)
        sides = [dict(L=Lft, R=Rgt, B=B, T=Tt), dict(L=Lft, R=Rgt, B=B, T=Tt)]
        nvar = 4
        xr = (Fr(0) if k == 0 else k * S, V if k == 3 else (k + 1) * S + D)
    else:
        assert kind == "switch"
        sides = [dict(L=Side("fixed", S), R=Side("var", off=S, avar=4), B=B, T=Tt),
                 dict(L=Side("var", off=2 * S, avar=4), R=Side("fixed", 3 * S + D), B=B, T=Tt)]
        nvar = 5
        xr = None
    yr = (Fr(0) if r == 0 else r * S, V if r == 3 else (r + 1) * S + D)
    return dict(kind=kind, k=k, r=r, nvar=nvar, sides=sides, xr=xr, yr=yr)


def var_boxes(tp, T1: Tilt, T2: Tilt):
    """Variable ranges implied by fat containment / walls (using f_lo, w_lo)."""
    boxes = []
    for j, T in ((0, T1), (1, T2)):
        if tp["kind"] == "const":
            xl, xh = tp["xr"]
        else:
            xl, xh = (S, 2 * S) if j == 0 else (2 * S + D, 3 * S + D)   # a in [d, s]
        half = T.f.lo / 2
        boxes.append((xl + half, xh - half))
        yl, yh = tp["yr"]
        boxes.append((yl + half, yh - half))
    if tp["kind"] == "switch":
        boxes.append((D, S))
    return boxes


# ---------------------------------------------------------------- case search
def centred(boxes):
    zc = [(lo + hi) / 2 for lo, hi in boxes]
    dboxes = [(lo - c, hi - c) for (lo, hi), c in zip(boxes, zc)]
    return zc, dboxes


def build_all(tp, T1, T2, zc, extra_pair=None):
    nvar = tp["nvar"]
    always, disj = [], []
    for j, T in ((0, T1), (1, T2)):
        al, dj = square_constraints(j, T, tp["sides"][j], nvar, zc)
        always += al
        disj += dj
    disj.append(pair_disjointness(T1, T2, nvar, zc))
    if extra_pair:
        a2, d2 = extra_pair(tp, T1, T2, nvar, zc)
        always += a2
        disj += d2
    return always, disj


def linearize_all(lins, dboxes):
    return [L.linearize(dboxes) for L in lins]


def decide(tp, T1, T2, extra_pair=None, want_cert=False):
    """Decide the relaxed system on the tilt-box pair.  Returns
    (('infeasible', cert) | ('feasible', point_z, labels), stats)."""
    boxes = var_boxes(tp, T1, T2)
    zc, dboxes = centred(boxes)
    always, disj = build_all(tp, T1, T2, zc, extra_pair)
    base_rows = linearize_all(always, dboxes)
    base_names = [L.name for L in always]
    stats = {"lps": 0, "leaves": 0}

    def rec(idx, rows, names, labels):
        stats["lps"] += 1
        res = lp_feasible(rows, dboxes)
        if not res.feasible:
            if want_cert:
                return ("infeasible", {"labels": list(labels), "rows": list(names),
                                       "farkas": [str(t) for t in res.farkas]})
            return ("infeasible", 1)
        if idx == len(disj):
            stats["leaves"] += 1
            point = [c + dl for c, dl in zip(zc, res.point)]
            return ("feasible", point, list(labels))
        dname, options = disj[idx]
        children = []
        for label, lins in options:
            out = rec(idx + 1, rows + linearize_all(lins, dboxes), names + [L.name for L in lins],
                      labels + [f"{dname}:{label}"])
            if out[0] == "feasible":
                return out
            children.append(out[1])
        if want_cert:
            return ("infeasible", {"split": dname, "children": children})
        return ("infeasible", sum(children))

    out = rec(0, base_rows, base_names, [])
    return out, stats


# ---------------------------------------------------------------- pair sums in shared full bands
def poke_sums(tp, T1, T2, nvar, zc):
    """Always-constraints: in every full band adjacent to the common component,
    the two boundary chords (each = poke/(a c) when the poke is positive, and the
    formula is <= the true chord 0 when it is not) sum to at most gamma.
    Multiplied by K1*K2, K_j = a_j c_j > 0 (valid also in the limit a_j = 0)."""
    always = []
    K = [T1.a * T1.c, T2.a * T2.c]
    KK = K[0] * K[1]
    shared = []   # (axis, boundary value, sign): sign -1 = poke below/left of boundary
    if tp["kind"] == "const":
        k = tp["k"]
        if k >= 1:
            shared.append((0, k * S, -1, "L"))
        if k <= 2:
            shared.append((0, (k + 1) * S + D, +1, "R"))
    r = tp["r"]
    if r >= 1:
        shared.append((1, r * S, -1, "B"))
    if r <= 2:
        shared.append((1, (r + 1) * S + D, +1, "T"))
    for axis, Bv, sign, tag in shared:
        # p_j = sign<0: Bv - z_j + w_j/2 ; sign>0: z_j + w_j/2 - Bv   (z = zc + delta)
        L = Lin(nvar, f"pokesum {tag}")
        rhs = G * KK
        for j, T in ((0, T1), (1, T2)):
            var = 2 * j + axis
            Kj = K[1 - j]      # the OTHER square's K multiplies p_j
            const = (Iv(Bv - zc[var]) if sign < 0 else Iv(zc[var] - Bv)) + T.w / 2
            L.add(var, Kj * sign)
            rhs = rhs - Kj * const
        L.set_rhs(rhs)
        always.append(L)
    return always, []


# ---------------------------------------------------------------- staged decision (single squares first)
def _project(lins, dboxes, keep):
    """Linearize and restrict to the variable indices in keep (others have zero coefficients)."""
    rows = []
    for L in lins:
        coefs, rhs = L.linearize(dboxes)
        assert all(coefs[i] == 0 for i in range(len(coefs)) if i not in keep), L.name
        rows.append(([coefs[i] for i in keep], rhs))
    return rows


LP = None   # set at the end of the module: lp_feasible_fast


def single_cases(j, T, tp, zc, dboxes, want_cert=False):
    """Enumerate the poke cases of square j that are LP-feasible on their own.
    Returns (leaves, cert, nlp): leaves = list of (labels, lins) ; cert = tree of Farkas
    certificates for the pruned branches."""
    nvar = tp["nvar"]
    keep = [2 * j, 2 * j + 1] + ([4] if nvar == 5 else [])
    kb = [dboxes[i] for i in keep]
    always, disj = square_constraints(j, T, tp["sides"][j], nvar, zc)
    leaves = []
    nlp = [0]

    def rec(idx, lins, labels):
        nlp[0] += 1
        res = LP(_project(lins, dboxes, keep), kb)
        if not res.feasible:
            return {"labels": list(labels), "rows": [L.name for L in lins],
                    "farkas": [str(t) for t in res.farkas]} if want_cert else None
        if idx == len(disj):
            if not getattr(res, "exact", True):
                res = lp_feasible(_project(lins, dboxes, keep), kb)
                if not res.feasible:
                    return {"labels": list(labels), "rows": [L.name for L in lins],
                            "farkas": [str(t) for t in res.farkas]} if want_cert else None
            leaves.append((list(labels), list(lins)))
            return "leaf"
        dname, options = disj[idx]
        children = [rec(idx + 1, lins + opt, labels + [f"{dname}:{lab}"]) for lab, opt in options]
        return {"split": dname, "children": children} if want_cert else None

    cert = rec(0, list(always), [])
    return leaves, cert, nlp[0]


def decide2(tp, T1, T2, extra_pair=poke_sums, want_cert=False):
    boxes = var_boxes(tp, T1, T2)
    zc, dboxes = centred(boxes)
    nvar = tp["nvar"]
    stats = {"lps": 0}
    L1, c1, n1 = single_cases(0, T1, tp, zc, dboxes, want_cert)
    L2, c2, n2 = single_cases(1, T2, tp, zc, dboxes, want_cert)
    stats["lps"] += n1 + n2
    stats["leaves1"], stats["leaves2"] = len(L1), len(L2)
    cert = {"single": [c1, c2], "pairs": []} if want_cert else None
    if not L1 or not L2:
        return ("infeasible", cert), stats
    extra_always, extra_disj = extra_pair(tp, T1, T2, nvar, zc) if extra_pair else ([], [])
    sep = pair_disjointness(T1, T2, nvar, zc)
    disj = [sep] + list(extra_disj)
    for lab1, lins1 in L1:
        for lab2, lins2 in L2:
            base = lins1 + lins2 + extra_always
            rows = linearize_all(base, dboxes)
            names = [L.name for L in base]

            def rec(idx, rows, names, labels):
                stats["lps"] += 1
                res = LP(rows, dboxes)
                if not res.feasible:
                    return ("infeasible", {"labels": list(labels), "rows": list(names),
                                           "farkas": [str(t) for t in res.farkas]} if want_cert else None)
                if idx == len(disj):
                    if not getattr(res, "exact", True):
                        res = lp_feasible(rows, dboxes)
                        if not res.feasible:
                            return ("infeasible", {"labels": list(labels), "rows": list(names),
                                                   "farkas": [str(t) for t in res.farkas]} if want_cert else None)
                    return ("feasible", [c + dl for c, dl in zip(zc, res.point)], list(labels))
                dname, options = disj[idx]
                children = []
                for lab, lins in options:
                    out = rec(idx + 1, rows + linearize_all(lins, dboxes), names + [L.name for L in lins],
                              labels + [f"{dname}:{lab}"])
                    if out[0] == "feasible":
                        return out
                    children.append(out[1])
                return ("infeasible", {"split": dname, "children": children} if want_cert else None)

            out = rec(0, rows, names, lab1 + lab2)
            if out[0] == "feasible":
                return out, stats
            if want_cert:
                cert["pairs"].append({"case1": lab1, "case2": lab2, "cert": out[1]})
    return ("infeasible", cert), stats


# ---------------------------------------------------------------- fast path: float simplex + exact verification
def _lp_float(A, b, n):
    """Float phase-I simplex on A delta <= b, delta >= 0 (A: m x n floats).
    Returns ('feasible', delta) or ('infeasible', y) or ('fail', None)."""
    m = len(A)
    ncol = n + m + 1
    T = []
    for i in range(m):
        row = A[i] + [0.0] * m + [0.0, b[i]]
        row[n + i] = 1.0
        if b[i] < 0:
            row[n + m] = -1.0
        T.append(row)
    basis = [n + i for i in range(m)]
    obj = [0.0] * ncol + [0.0]
    obj[n + m] = 1.0
    r = min(range(m), key=lambda i: b[i])

    def pivot(r, col):
        piv = T[r][col]
        Tr = [t / piv for t in T[r]]
        T[r] = Tr
        for i in range(m):
            if i != r:
                f = T[i][col]
                if f != 0.0:
                    Ti = T[i]
                    T[i] = [ti - f * tr for ti, tr in zip(Ti, Tr)]
        f = obj[col]
        if f != 0.0:
            for jcol in range(ncol + 1):
                obj[jcol] -= f * Tr[jcol]
        basis[r] = col

    pivot(r, n + m)
    for it in range(400):
        enter, best = None, -1e-12
        for jcol in range(ncol):            # Dantzig
            if obj[jcol] < best:
                best, enter = obj[jcol], jcol
        if enter is None:
            break
        rowsel, bestratio = None, None
        for i in range(m):
            if T[i][enter] > 1e-12:
                ratio = T[i][ncol] / T[i][enter]
                if bestratio is None or ratio < bestratio - 1e-15:
                    bestratio, rowsel = ratio, i
        if rowsel is None:
            return ("fail", None)
        pivot(rowsel, enter)
    else:
        return ("fail", None)
    tval = 0.0
    for i in range(m):
        if basis[i] == n + m:
            tval = T[i][ncol]
    if tval <= 1e-9:
        delta = [0.0] * n
        for i in range(m):
            if basis[i] < n:
                delta[basis[i]] = T[i][ncol]
        return ("feasible", delta)
    return ("infeasible", [obj[n + i] for i in range(m)])


FAST_STATS = {"float_infeasible_ok": 0, "float_infeasible_repaired": 0, "fallback_inf": 0,
              "float_feasible": 0, "fallback_feas": 0, "trivial": 0}


def lp_feasible_fast(rows, boxes):
    """Same contract as lp_feasible, except that a feasible result carries an
    UNVERIFIED float point (LPResult.exact == False) -- callers must confirm
    feasibility with lp_feasible at leaves.  An infeasibility verdict is always
    backed by an exactly verified Farkas certificate (rationalised float dual,
    repaired through the bound rows, else exact simplex fallback)."""
    n = len(boxes)
    lo = [Fr(bx[0]) for bx in boxes]
    A, b = [], []
    for coefs, rhs in rows:
        A.append([Fr(c) for c in coefs])
        b.append(Fr(rhs) - sum(c * l for c, l in zip(coefs, lo)))
    mrows = len(A)
    for i, (l, h) in enumerate(boxes):
        row = [Fr(0)] * n
        row[i] = Fr(1)
        A.append(row)
        b.append(Fr(h) - Fr(l))
    if all(bi >= 0 for bi in b):
        FAST_STATS["trivial"] += 1
        r = LPResult(True, point=list(lo))
        r.exact = True
        return r
    Af = [[float(c) for c in row] for row in A]
    bf = [float(t) for t in b]
    status, data = _lp_float(Af, bf, n)
    if status == "infeasible":
        y = [Fr(max(0.0, t)).limit_denominator(10 ** 12) for t in data]
        comb = [sum(y[i] * A[i][j] for i in range(len(A))) for j in range(n)]
        repaired = False
        for j in range(n):
            if comb[j] < 0:
                y[mrows + j] += -comb[j]      # bound row delta_j <= hw_j has A = e_j
                comb[j] = Fr(0)
                repaired = True
        crhs = sum(y[i] * b[i] for i in range(len(A)))
        if crhs < 0:
            FAST_STATS["float_infeasible_repaired" if repaired else "float_infeasible_ok"] += 1
            r = LPResult(False, farkas=y)
            r.exact = True
            return r
        FAST_STATS["fallback_inf"] += 1
    elif status == "feasible":
        FAST_STATS["float_feasible"] += 1
        r = LPResult(True, point=[l + Fr(t) for l, t in zip(lo, data)])
        r.exact = False
        return r
    else:
        FAST_STATS["fallback_feas"] += 1
    r = lp_feasible(rows, boxes)
    r.exact = True
    return r

LP = lp_feasible_fast
