"""jx_lp.py -- linear relaxation of R AND X over tilt boxes, with a branch tree
whose leaves carry exact Farkas certificates.  Family A-JX, worker joint-x-decide.

Provenance (disclosed): the float phase-I simplex with rational dual repair and
the exact Bland simplex are adapted from run-01 joint-budget-relaxation/joint_lp.py
(same team, commit 70ac1e4).  The class definitions (components of the complement
of X_4 / Y_4), the tilt enclosures (w_lo fixed, see REPORT), the constraint
generator and the branching rule are new.  Every certificate is re-checked by
jx_verify.py, which imports nothing from this file.

Model (derivations in JX.md sections 3-4).  Class = (column type, r).  Each
square j in {0,1} has a column component [XL_j, XR_j] and the row component
[YB, YT]; a side is ('wall',), ('fixed', value) or ('var', off) meaning
off + b with the kappa jump b (variable 4, range [d, s]).
Rows (all necessary conditions of R AND X for an actual packing):
  cont   container  x - w/2 >= 0, x + w/2 <= V, same for y;
  fat    fat containment  x - f/2 >= XL, x + f/2 <= XR (non-wall sides), same rows;
  psum   shared non-wall side: p_1 K_2 + p_2 K_1 <= gamma K_1 K_2 (K = a c, p = poke);
Disjunctions:
  side j S: 'np' (no strict poke: x - w/2 >= XL) | 'm<k>' (poke, and the chord on the
            boundary line lies in [k, k+gamma]: two edge-line conditions);
  sat:      one of 8 separating-axis conditions.
Linearisation over a tilt box: centred variables delta = z - zc on the variable box;
a row sum_i c_i(theta) delta_i <= R(theta) with c_i in [lo_i, hi_i], R in [.., R_hi]
is relaxed to sum_i mid_i delta_i <= R_hi + sum_i rad_i max|delta_i|.
"""
from fractions import Fraction as Fr

# ---------------------------------------------------------------- scale
V = Fr(11689, 2500)
G = V - 4


class Sc:
    def __init__(self, s=Fr(3937, 4000)):
        self.s = Fr(s)
        self.d = V - 4 * self.s
        self.io = (1 - self.s) / 2
        self.sg = 1 - self.d / 64
        self.de = self.sg - self.s
        assert self.de > 0 and 0 < self.d < self.s < 1


SC = Sc()
MMAX = Fr(41422, 100000)            # > sqrt2 - 1
assert MMAX * MMAX + 2 * MMAX - 1 > 0
M45 = Fr(4142, 10000)               # < sqrt2 - 1
assert M45 * M45 + 2 * M45 - 1 < 0
SQRT2_HI = Fr(141421357, 100000000)
assert SQRT2_HI ** 2 > 2


# ---------------------------------------------------------------- intervals
class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        lo = Fr(lo)
        hi = lo if hi is None else Fr(hi)
        assert lo <= hi
        self.lo, self.hi = lo, hi

    def __add__(self, o):
        o = iv(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-iv(o))

    def __rsub__(self, o):
        return iv(o) - self

    def __mul__(self, o):
        o = iv(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(p), max(p))

    __rmul__ = __mul__

    def half(self):
        return Iv(self.lo / 2, self.hi / 2)

    def abs(self):
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return Iv(0, max(-self.lo, self.hi))

    def mid(self):
        return (self.lo + self.hi) / 2

    def rad(self):
        return (self.hi - self.lo) / 2


def iv(o):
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
    """sigma in {+1,-1}; m = tan(|t|/2) in [m0, m1] subset [0, MMAX].
    c decreasing, a increasing on [0,1]; w unimodal with max sqrt2 at m = sqrt2-1,
    so w_lo = min(w(m0), w(m1)), w_hi = w(m1) if m1 <= M45 else SQRT2_HI;
    f = w - G(w^2-1) decreasing in w (w >= 1, 2Gw > 1): f in [f(w_hi), f(w_lo)];
    K = a c = (w^2-1)/2 in [(w_lo^2-1)/2, (w_hi^2-1)/2]."""

    def __init__(self, sigma, m0, m1):
        m0, m1 = Fr(m0), Fr(m1)
        assert sigma in (1, -1) and 0 <= m0 <= m1 <= MMAX
        self.sigma, self.m0, self.m1 = sigma, m0, m1
        self.c = Iv(c_of(m1), c_of(m0))
        self.a = Iv(a_of(m0), a_of(m1))
        wlo = min(w_of(m0), w_of(m1))
        whi = w_of(m1) if m1 <= M45 else SQRT2_HI
        assert wlo <= whi
        self.w = Iv(wlo, whi)
        self.f = Iv(f_of_w(whi), f_of_w(wlo))
        self.K = Iv((wlo * wlo - 1) / 2, (whi * whi - 1) / 2)
        self.sn = self.a if sigma > 0 else -self.a
        self.u = (self.c, self.sn)
        self.v = (-self.sn, self.c)

    def key(self):
        return (self.sigma, self.m0, self.m1)

    def split(self):
        mm = (self.m0 + self.m1) / 2
        return Tilt(self.sigma, self.m0, mm), Tilt(self.sigma, mm, self.m1)


def neg(n):
    return (-n[0], -n[1])


def scal(k, n):
    return (k * n[0], k * n[1]) if k > 0 else neg(n)


# ---------------------------------------------------------------- classes
COLTYPES = ["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f", "SW"]


def col_sides(ct, sc=SC, mode="X"):
    """Column components [XL, XR] of the two squares (JX.md section 3).
    mode 'X': components of [0,V] minus X_4 (R AND X); mode 'R': family C's
    classical components (R only, used for controls)."""
    s, d, io, de = sc.s, sc.d, sc.io, sc.de
    if mode == "R":
        io, de = Fr(0), Fr(0)
    W = ("wall",)
    fx = lambda v: ("fixed", v)
    va = lambda off: ("var", off)
    if mode == "R":
        t = {"C0": (W, fx(s + d)), "C1c": (fx(s), fx(2 * s + d)), "C2c": (fx(2 * s), fx(3 * s + d)),
             "C3": (fx(3 * s), W), "C1i": (fx(s), va(s)), "C1f": (va(s), fx(2 * s + d)),
             "C2i": (fx(2 * s), va(2 * s)), "C2f": (va(2 * s), fx(3 * s + d))}
        if ct == "SW":
            return [(fx(s), va(s)), (va(2 * s), fx(3 * s + d))]
        if ct == "ALTCTRL":            # s' control: Q1 column 1, Q2 in the gap [3s, 3s+d]
            return [(fx(s), fx(2 * s + d)), (fx(3 * s), fx(3 * s + d))]
        return [t[ct], t[ct]]
    t = {
        "C0": (W, fx(s + d - io - 2 * de)),
        "C1c": (fx(s + io), fx(2 * s + d - io - de)),
        "C2c": (fx(2 * s + io + de), fx(3 * s + d - io)),
        "C3": (fx(3 * s + io + 2 * de), W),
        "C1i": (fx(s + io), va(s)),
        "C1f": (va(s), fx(2 * s + d - io - de)),
        "C2i": (fx(2 * s + io + de), va(2 * s)),
        "C2f": (va(2 * s), fx(3 * s + d - io)),
    }
    if ct == "SW":
        return [(fx(s + io), va(s)), (va(2 * s), fx(3 * s + d - io))]
    return [t[ct], t[ct]]


def row_sides(r, sc=SC, mode="X"):
    s, d, io, de = sc.s, sc.d, sc.io, sc.de
    if mode == "R":
        io, de = Fr(0), Fr(0)
    W = ("wall",)
    return {0: (W, ("fixed", s + d - io - 2 * de)),
            1: (("fixed", s + io), ("fixed", 2 * s + d - io - de)),
            2: (("fixed", 2 * s + io + de), ("fixed", 3 * s + d - io)),
            3: (("fixed", 3 * s + io + 2 * de), W)}[r]


def make_class(ct, r, sc=SC, mode="X"):
    cs = col_sides(ct, sc, mode)
    rs = row_sides(r, sc, mode)
    sides = [dict(L=cs[j][0], R=cs[j][1], B=rs[0], T=rs[1]) for j in (0, 1)]
    nvar = 5 if any(sd[0] == "var" for j in (0, 1) for sd in cs[j]) else 4
    return dict(ct=ct, r=r, sc=sc, sides=sides, nvar=nvar, same=(cs[0] == cs[1]), mode=mode)


def side_range(side, sc, lowend):
    """numeric range of a side's coordinate over b in [d, s] (for the variable box)."""
    if side[0] == "wall":
        return Fr(0) if lowend else V
    if side[0] == "fixed":
        return side[1]
    return side[1] + (sc.d if lowend else sc.s)


def var_box(cl, T):
    """Variable box implied by fat containment (f >= f_lo) and b in [d, s]."""
    sc = cl["sc"]
    box = []
    for j in (0, 1):
        sd = cl["sides"][j]
        h = T[j].f.lo / 2
        box.append((side_range(sd["L"], sc, True) + h, side_range(sd["R"], sc, False) - h))
        box.append((side_range(sd["B"], sc, True) + h, side_range(sd["T"], sc, False) - h))
    if cl["nvar"] == 5:
        box.append((sc.d, sc.s))
    return box


# ---------------------------------------------------------------- rows
class Row:
    __slots__ = ("name", "coef", "R")

    def __init__(self, name, nvar):
        self.name = name
        self.coef = [Iv(0) for _ in range(nvar)]
        self.R = Iv(0)

    def add(self, i, c):
        self.coef[i] = self.coef[i] + iv(c)
        return self


def bnd(side, zc):
    """boundary value in centred form: (constant Iv, has_var)."""
    if side[0] == "fixed":
        return Iv(side[1]), False
    return Iv(side[1] + zc[4]), True


AX = {"L": 0, "R": 0, "B": 1, "T": 1}
SG = {"L": -1, "R": 1, "B": -1, "T": 1}


def edge_normals(T, S):
    """The two outward edge normals at the extreme vertex on side S, ordered
    (first, second): for L/R by n_y (lower first), for B/T by n_x (left first)."""
    u, v, sg = T.u, T.v, T.sigma
    cand = {"L": [neg(u), scal(sg, v)], "R": [u, scal(-sg, v)],
            "B": [neg(v), scal(-sg, u)], "T": [v, scal(sg, u)]}[S]
    comp = 1 if AX[S] == 0 else 0
    if cand[0][comp].hi <= 0 and cand[1][comp].lo >= 0:
        return cand[0], cand[1]
    if cand[1][comp].hi <= 0 and cand[0][comp].lo >= 0:
        return cand[1], cand[0]
    raise ValueError("unclassifiable normals")


def square_rows(cl, j, T, zc):
    """(always rows, disjunctions) for square j."""
    nv = cl["nvar"]
    X, Y = 2 * j, 2 * j + 1
    always, disj = [], []
    hw, hf = T.w.half(), T.f.half()
    for S in ("L", "R", "B", "T"):
        ax, sgn = AX[S], SG[S]
        var = X if ax == 0 else Y
        vc = zc[var]
        # container
        r = Row(f"cont:{j}:{S}", nv).add(var, sgn)
        r.R = (Iv(vc) - hw) if sgn < 0 else (Iv(V - vc) - hw)
        always.append(r)
        side = cl["sides"][j][S]
        if side[0] == "wall":
            continue
        Bc, hv = bnd(side, zc)
        # sgn<0: z - f/2 >= B  <=> -delta + delta_b <= vc - Bc - f/2
        # sgn>0: z + f/2 <= B  <=>  delta - delta_b <= Bc - vc - f/2
        base = (Iv(vc) - Bc) if sgn < 0 else (Bc - Iv(vc))
        r = Row(f"fat:{j}:{S}", nv).add(var, sgn)
        if hv:
            r.add(4, -sgn)
        r.R = base - hf
        always.append(r)
        opts = []
        r = Row(f"np:{j}:{S}", nv).add(var, sgn)
        if hv:
            r.add(4, -sgn)
        r.R = base - hw
        opts.append(("np", [r]))
        n1, n2 = edge_normals(T, S)
        for m in range(5):
            rows = []
            r = Row(f"pe:{j}:{S}:{m}", nv).add(var, -sgn)
            if hv:
                r.add(4, sgn)
            r.R = hw - base
            rows.append(r)
            for n, mv, tag in ((n1, Fr(m), "lo"), (n2, Fr(m) + G, "hi")):
                # n.(P - z) >= 1/2 with P = (B, mv) (ax 0) or (mv, B) (ax 1)
                r = Row(f"pw:{j}:{S}:{m}:{tag}", nv).add(X, n[0]).add(Y, n[1])
                nb = n[0] if ax == 0 else n[1]
                no = n[1] if ax == 0 else n[0]
                oc = zc[Y] if ax == 0 else zc[X]
                if hv:
                    r.add(4, -nb)
                r.R = nb * (Bc - Iv(vc)) + no * Iv(mv - oc) - Fr(1, 2)
                rows.append(r)
            opts.append((f"m{m}", rows))
        disj.append((f"side:{j}:{S}", opts))
    return always, disj


def pair_rows(cl, T, zc):
    nv = cl["nvar"]
    always = []
    K = [T[0].K, T[1].K]
    KK = K[0] * K[1]
    for S in ("L", "R", "B", "T"):
        s0, s1 = cl["sides"][0][S], cl["sides"][1][S]
        if s0[0] == "wall" or s0 != s1:
            continue
        ax, sgn = AX[S], SG[S]
        Bc, hv = bnd(s0, zc)
        r = Row(f"psum:{S}", nv)
        R = G * KK
        for j in (0, 1):
            var = 2 * j + ax
            Ko = K[1 - j]
            # sgn<0: p_j = B - z_j + w_j/2 ; sgn>0: p_j = z_j + w_j/2 - B
            const = ((Bc - Iv(zc[var])) if sgn < 0 else (Iv(zc[var]) - Bc)) + T[j].w.half()
            r.add(var, Ko * sgn)
            if hv:
                r.add(4, Ko * (-sgn))
            R = R - Ko * const
        r.R = R
        always.append(r)
    # SAT disjunction
    opts = []
    dz = (Iv(zc[2] - zc[0]), Iv(zc[3] - zc[1]))
    frames = [("u0", T[0].u, T[1]), ("v0", T[0].v, T[1]), ("u1", T[1].u, T[0]), ("v1", T[1].v, T[0])]
    for nm, n, o in frames:
        H = ((n[0] * o.u[0] + n[1] * o.u[1]).abs() + (n[0] * o.v[0] + n[1] * o.v[1]).abs()).half()
        for sg, tg in ((1, "+"), (-1, "-")):
            r = Row(f"sat:{nm}{tg}", nv)
            r.add(0, sg * n[0]).add(1, sg * n[1]).add(2, -sg * n[0]).add(3, -sg * n[1])
            r.R = sg * (n[0] * dz[0] + n[1] * dz[1]) - Fr(1, 2) - H
            opts.append((f"{nm}{tg}", [r]))
    return always, [("sat", opts)]


def build(cl, T):
    box = var_box(cl, T)
    zc = [(lo + hi) / 2 for lo, hi in box]
    dbox = [(lo - c, hi - c) for (lo, hi), c in zip(box, zc)]
    always, disj = [], []
    for j in (0, 1):
        a, dj = square_rows(cl, j, T[j], zc)
        always += a
        disj += dj
    a, dj = pair_rows(cl, T, zc)
    always += a
    disj = dj + disj          # SAT first
    return box, zc, dbox, always, disj


def lin(row, dbox):
    coefs = [c.mid() for c in row.coef]
    rhs = row.R.hi + sum(c.rad() * max(abs(lo), abs(hi)) for c, (lo, hi) in zip(row.coef, dbox))
    return coefs, rhs


# ---------------------------------------------------------------- LP (adapted from run-01 joint_lp.py)
class LPRes:
    def __init__(self, feasible, point=None, farkas=None, exact=True):
        self.feasible, self.point, self.farkas, self.exact = feasible, point, farkas, exact


def _setup(rows, dbox):
    n = len(dbox)
    lo = [Fr(b[0]) for b in dbox]
    A, b = [], []
    for coefs, rhs in rows:
        A.append([Fr(c) for c in coefs])
        b.append(Fr(rhs) - sum(c * l for c, l in zip(coefs, lo)))
    for i, (l, h) in enumerate(dbox):
        row = [Fr(0)] * n
        row[i] = Fr(1)
        A.append(row)
        b.append(Fr(h) - Fr(l))
    return n, lo, A, b


def lp_exact(rows, dbox):
    n, lo, A, b = _setup(rows, dbox)
    m = len(A)
    if all(bi >= 0 for bi in b):
        return LPRes(True, point=list(lo))
    ncol = n + m + 1
    T = []
    for i in range(m):
        row = A[i] + [Fr(0)] * m + [Fr(0), b[i]]
        row[n + i] = Fr(1)
        if b[i] < 0:
            row[n + m] = Fr(-1)
        T.append(row)
    basis = [n + i for i in range(m)]
    obj = [Fr(0)] * (ncol + 1)
    obj[n + m] = Fr(1)
    r = min(range(m), key=lambda i: (b[i], i))
    _pivot(T, obj, basis, r, n + m)
    it = 0
    while True:
        it += 1
        if it > 20000:
            raise RuntimeError("simplex iteration limit")
        enter = next((jc for jc in range(ncol) if obj[jc] < 0), None)
        if enter is None:
            break
        best = None
        for i in range(m):
            if T[i][enter] > 0:
                ratio = T[i][ncol] / T[i][enter]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[i] < basis[best[1]]):
                    best = (ratio, i)
        _pivot(T, obj, basis, best[1], enter)
    tval = sum((T[i][ncol] for i in range(m) if basis[i] == n + m), Fr(0))
    if tval == 0:
        dl = [Fr(0)] * n
        for i in range(m):
            if basis[i] < n:
                dl[basis[i]] = T[i][ncol]
        point = [l + x for l, x in zip(lo, dl)]
        for coefs, rhs in rows:
            assert sum(c * p for c, p in zip(coefs, point)) <= rhs
        return LPRes(True, point=point)
    y = [obj[n + i] for i in range(m)]
    assert all(t >= 0 for t in y)
    comb = [sum(y[i] * A[i][j] for i in range(m)) for j in range(n)]
    assert all(c >= 0 for c in comb) and sum(y[i] * b[i] for i in range(m)) < 0
    return LPRes(False, farkas=y[:len(rows)])


def _pivot(T, obj, basis, r, col):
    piv = T[r][col]
    T[r] = [t / piv for t in T[r]]
    for i in range(len(T)):
        if i != r and T[i][col] != 0:
            f = T[i][col]
            T[i] = [a - f * b for a, b in zip(T[i], T[r])]
    if obj[col] != 0:
        f = obj[col]
        for jc in range(len(obj)):
            obj[jc] -= f * T[r][jc]
    basis[r] = col


def _lp_float(A, b, n):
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
    obj = [0.0] * (ncol + 1)
    obj[n + m] = 1.0

    def pivot(r, col):
        piv = T[r][col]
        Tr = [t / piv for t in T[r]]
        T[r] = Tr
        for i in range(m):
            if i != r:
                f = T[i][col]
                if f != 0.0:
                    T[i] = [a - f * c for a, c in zip(T[i], Tr)]
        f = obj[col]
        if f != 0.0:
            for jc in range(ncol + 1):
                obj[jc] -= f * Tr[jc]
        basis[r] = col

    pivot(min(range(m), key=lambda i: b[i]), n + m)
    for _ in range(2000):
        enter, best = None, -1e-11
        for jc in range(ncol):
            if obj[jc] < best:
                best, enter = obj[jc], jc
        if enter is None:
            break
        rs, br = None, None
        for i in range(m):
            if T[i][enter] > 1e-12:
                ratio = T[i][ncol] / T[i][enter]
                if br is None or ratio < br - 1e-15:
                    br, rs = ratio, i
        if rs is None:
            return ("fail", None)
        pivot(rs, enter)
    else:
        return ("fail", None)
    tval = sum(T[i][ncol] for i in range(m) if basis[i] == n + m)
    if tval <= 1e-10:
        dl = [0.0] * n
        for i in range(m):
            if basis[i] < n:
                dl[basis[i]] = T[i][ncol]
        return ("feasible", dl)
    return ("infeasible", [obj[n + i] for i in range(m)])


STATS = {"float_inf": 0, "exact_inf": 0, "float_feas": 0, "exact_feas": 0}


def lp(rows, dbox):
    """Infeasible verdicts always carry an exactly verified Farkas vector (row
    multipliers only; bound multipliers are implied).  Feasible verdicts may be
    float (exact=False)."""
    n, lo, A, b = _setup(rows, dbox)
    mrows = len(rows)
    if all(bi >= 0 for bi in b):
        return LPRes(True, point=list(lo))
    st, data = _lp_float([[float(c) for c in r] for r in A], [float(t) for t in b], n)
    if st == "infeasible":
        y = [Fr(max(0.0, t)).limit_denominator(10 ** 9) for t in data]
        comb = [sum(y[i] * A[i][j] for i in range(len(A))) for j in range(n)]
        for j in range(n):
            if comb[j] < 0:
                y[mrows + j] += -comb[j]
                comb[j] = Fr(0)
        if sum(y[i] * b[i] for i in range(len(A))) < 0:
            STATS["float_inf"] += 1
            return LPRes(False, farkas=y[:mrows])
    elif st == "feasible":
        STATS["float_feas"] += 1
        return LPRes(True, point=[l + Fr(t) for l, t in zip(lo, data)], exact=False)
    res = lp_exact(rows, dbox)
    STATS["exact_inf" if not res.feasible else "exact_feas"] += 1
    return res


# ---------------------------------------------------------------- branch tree
def sat_by(point, lins, tol=0):
    return all(sum(c * p for c, p in zip(co, point)) <= rhs + tol for co, rhs in lins)


def decide(cl, T, want_cert=True, max_nodes=20000):
    """Returns (status, data, stats): status 'infeasible' with a certificate tree,
    'feasible' with (point z, chosen options), or 'budget'."""
    box, zc, dbox, always, disj = build(cl, T)
    lin_always = [lin(r, dbox) for r in always]
    lin_opts = {dn: [(lab, [lin(r, dbox) for r in rows], [r.name for r in rows]) for lab, rows in opts]
                for dn, opts in disj}
    stats = {"nodes": 0}

    def node(rows, names, remaining, chosen):
        stats["nodes"] += 1
        if stats["nodes"] > max_nodes:
            raise OverflowError
        res = lp(rows, dbox)
        if not res.feasible:
            y = {nm: str(t) for nm, t in zip(names, res.farkas) if t != 0}
            return ("inf", {"y": y})
        pt = [float(t) for t in res.point]
        # choose the unsatisfied disjunction with the fewest options satisfied (float check)
        target = None
        for dn in remaining:
            if not any(sat_by(pt, ls, 1e-12) for _, ls, _ in lin_opts[dn]):
                target = dn
                break
        if target is None:
            ex = lp_exact(rows, dbox) if not res.exact else res
            if not ex.feasible:
                y = {nm: str(t) for nm, t in zip(names, ex.farkas) if t != 0}
                return ("inf", {"y": y})
            for dn in remaining:
                if not any(sat_by(ex.point, ls) for _, ls, _ in lin_opts[dn]):
                    target = dn
                    break
            if target is None:
                pick = {dn: next(lab for lab, ls, _ in lin_opts[dn] if sat_by(ex.point, ls)) for dn in remaining}
                return ("feas", (ex.point, dict(chosen, **pick)))
        rest = [dn for dn in remaining if dn != target]
        kids = []
        for lab, ls, nms in lin_opts[target]:
            out = node(rows + ls, names + nms, rest, dict(chosen, **{target: lab}))
            if out[0] == "feas":
                return out
            kids.append(out[1])
        return ("inf", {"split": target, "ch": kids})

    try:
        out = node(lin_always, [r.name for r in always], [dn for dn, _ in disj], {})
    except OverflowError:
        return "budget", None, stats
    if out[0] == "inf":
        return "infeasible", out[1], stats
    pt, ch = out[1]
    z = [c + dl for c, dl in zip(zc, pt)]
    return "feasible", (z, ch), stats


def cert_size(c):
    if "y" in c:
        return 1
    return sum(cert_size(k) for k in c["ch"])
