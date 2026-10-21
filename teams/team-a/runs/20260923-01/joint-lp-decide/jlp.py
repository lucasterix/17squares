"""jlp.py -- exact linear relaxation LP(type, tilt box) of family C's relaxation R(r, kappa).

Provenance: rewritten from run-01 `joint_lp.py` (commit 70ac1e4, sha256 4e52c28e...,
copy in base/joint_lp.py).  Changes, each for a stated reason (see JOINT_BUDGET.md sec. 6):
  * BUG FIX (non-conservative enclosure): for a tilt box [m0, m1] with m1 > sqrt2 - 1 the old code
    used w_lo = w(m0); w is unimodal (max sqrt2 at m = sqrt2 - 1), so the minimum over the box is
    min(w(m0), w(m1)).  Fixed.
  * the core side s is a parameter (set_scale) so that the s' control can be run.
  * canonical row names (parsed by the independent verifier verify_certs.py), sparse Farkas
    certificates (row name -> multiplier), and certificate trees that record every disjunction.
  * the LP point of a feasible leaf is returned for testing with myR.py.

Everything that decides infeasibility is exact (fractions.Fraction).  Floats are used only inside
lp_feasible_fast to FIND a dual vector, which is then rationalised and verified exactly; a failed
verification falls back to the exact simplex.

Tilt parametrisation: m = tan(|t|/2) in [0, MMAX], sigma = sign of t; c = (1-m^2)/(1+m^2),
a = 2m/(1+m^2) = |sin t|, sn = sigma a, u = (c, sn), v = (-sn, c).  MMAX > sqrt2 - 1, so every
unsigned tilt in [0, 45 deg] is covered (a tilt in (45, 90) deg is the same square as one in
(-45, 0) deg).
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
G = V - 4                      # gamma = 1689/2500, independent of s
S = D = None


def set_scale(s):
    """Core side s (official 3937/4000); d = V - 4 s."""
    global S, D
    S = Fr(s)
    D = V - 4 * S
    assert 0 < D < S


set_scale(Fr(3937, 4000))
assert D == Fr(3693, 5000) and G == Fr(1689, 2500)

MMAX = Fr(41422, 100000)            # > tan(22.5 deg) = sqrt2 - 1
assert MMAX * MMAX + 2 * MMAX - 1 > 0
M45 = Fr(4142, 10000)               # < sqrt2 - 1
assert M45 * M45 + 2 * M45 - 1 < 0
SQRT2_HI = Fr(141421357, 100000000)
assert SQRT2_HI * SQRT2_HI > 2


# ---------------------------------------------------------------- intervals
class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        lo = Fr(lo)
        hi = lo if hi is None else Fr(hi)
        assert lo <= hi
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
        c = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(c), max(c))

    __rmul__ = __mul__

    def __truediv__(self, k):
        k = Fr(k)
        assert k > 0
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
        return f"[{self.lo},{self.hi}]"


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
    """sigma in {+1,-1}, m in [m0, m1] subset [0, MMAX].
    c decreasing, a increasing on [0, 1]; w unimodal with maximum sqrt2 at sqrt2 - 1;
    f = w - G (w^2 - 1) decreasing in w for w > 1/(2G) (true: w >= 1 > 1/(2G) = 0.74)."""

    def __init__(self, sigma, m0, m1):
        m0, m1 = Fr(m0), Fr(m1)
        assert sigma in (1, -1) and 0 <= m0 <= m1 <= MMAX
        self.sigma, self.m0, self.m1 = sigma, m0, m1
        self.c = Iv(c_of(m1), c_of(m0))
        self.a = Iv(a_of(m0), a_of(m1))
        self.sn = self.a if sigma > 0 else -self.a
        if m1 <= M45:
            wlo, whi = w_of(m0), w_of(m1)
        else:
            wlo, whi = min(w_of(m0), w_of(m1)), SQRT2_HI
        self.w = Iv(wlo, whi)
        self.f = Iv(f_of_w(whi), f_of_w(wlo))
        self.K = self.a * self.c            # a c = sin|t| cos t >= 0
        self.u = (self.c, self.sn)
        self.v = (-self.sn, self.c)

    def split(self):
        mm = (self.m0 + self.m1) / 2
        return Tilt(self.sigma, self.m0, mm), Tilt(self.sigma, mm, self.m1)

    def width(self):
        return self.m1 - self.m0

    def key(self):
        return [self.sigma, str(self.m0), str(self.m1)]


# ---------------------------------------------------------------- linear constraints
class Lin:
    """sum_i coef[i] * delta_i <= rhs with interval (parameter-dependent) coefficients."""
    __slots__ = ("coef", "rhs", "name")

    def __init__(self, nvar, name):
        self.coef = [Iv(0) for _ in range(nvar)]
        self.rhs = Iv(0)
        self.name = name

    def add(self, i, c):
        self.coef[i] = self.coef[i] + _iv(c)
        return self

    def set_rhs(self, r):
        self.rhs = _iv(r)
        return self

    def linearize(self, dboxes):
        """One linear inequality implied by the parametric one for every parameter in the box
        and every delta in dboxes: coef_mid . delta <= rhs.hi + sum rad_i max|delta_i|."""
        coefs, slack = [], Fr(0)
        for (lo, hi), cf in zip(dboxes, self.coef):
            coefs.append(cf.mid)
            slack += cf.rad * max(abs(lo), abs(hi))
        return coefs, self.rhs.hi + slack


def dotn(n, pt):
    return _iv(n[0]) * _iv(pt[0]) + _iv(n[1]) * _iv(pt[1])


class Side:
    """Component boundary: kind 'wall' | 'fixed' (value) | 'var' (value = off + variable avar)."""

    def __init__(self, kind, value=None, off=None, avar=None):
        self.kind, self.value, self.off, self.avar = kind, value, off, avar


NOPOKE = "nopoke"
GAPS = range(0, 5)


def square_constraints(j, T, sides, nvar, zc):
    """Rows for square j (0 or 1; variables x = 2j, y = 2j+1).  Returns (always, disjunctions)."""
    X, Y = 2 * j, 2 * j + 1
    Q = f"Q{j + 1}"
    always, disj = [], []
    s = T.sigma
    u, v = T.u, T.v
    neg = lambda n: (-n[0], -n[1])
    sv = v if s > 0 else neg(v)
    su = u if s > 0 else neg(u)
    half_w, half_f = T.w / 2, T.f / 2

    def boundary(side):
        if side.kind == "fixed":
            return Iv(side.value), None
        return Iv(side.off) + Iv(zc[side.avar]), side.avar

    for axis, keys in ((0, ("L", "R")), (1, ("B", "T"))):
        var = X if axis == 0 else Y
        vc = zc[var]
        oc = zc[Y if axis == 0 else X]
        for sidekey, sign in ((keys[0], -1), (keys[1], +1)):
            side = sides[sidekey]
            if side.kind == "wall":
                L = Lin(nvar, f"{Q} wall {sidekey}")
                L.add(var, sign).set_rhs(Iv(vc) - half_w if sign < 0 else Iv(V - vc) - half_w)
                always.append(L)
                continue
            Bc, avar = boundary(side)
            base = (Iv(vc) - Bc) if sign < 0 else (Bc - Iv(vc))
            L = Lin(nvar, f"{Q} fat {sidekey}")
            L.add(var, sign)
            if avar is not None:
                L.add(avar, -sign)
            L.set_rhs(base - half_f)
            always.append(L)
            options = []
            L = Lin(nvar, f"{Q} nopoke {sidekey}")
            L.add(var, sign)
            if avar is not None:
                L.add(avar, -sign)
            L.set_rhs(base - half_w)
            options.append((NOPOKE, [L]))
            if sidekey == "L":
                cand = [neg(u), sv]
            elif sidekey == "R":
                cand = [u, neg(sv)]
            elif sidekey == "B":
                cand = [neg(v), neg(su)]
            else:
                cand = [v, su]
            comp = 1 if axis == 0 else 0
            if cand[0][comp].hi <= 0 and cand[1][comp].lo >= 0:
                n_first, n_second = cand
            elif cand[1][comp].hi <= 0 and cand[0][comp].lo >= 0:
                n_second, n_first = cand
            else:
                raise ValueError("cannot classify edge normals")
            for m in GAPS:
                cons = []
                L = Lin(nvar, f"{Q} poke {sidekey} exists")
                L.add(var, -sign)
                if avar is not None:
                    L.add(avar, sign)
                L.set_rhs(-base + half_w)
                cons.append(L)
                for n, mval, tag in ((n_first, Fr(m), "lo"), (n_second, Fr(m) + G, "hi")):
                    L = Lin(nvar, f"{Q} poke {sidekey} m={m} {tag}")
                    L.add(X, n[0]).add(Y, n[1])
                    n_b = n[0] if axis == 0 else n[1]
                    n_o = n[1] if axis == 0 else n[0]
                    if avar is not None:
                        L.add(avar, -n_b)
                    L.set_rhs(n_b * (Bc - Iv(vc)) + n_o * Iv(mval - oc) - Fr(1, 2))
                    cons.append(L)
                options.append((f"m={m}", cons))
            disj.append((f"{Q} {sidekey}", options))
    return always, disj


def pair_disjointness(T1, T2, nvar, zc):
    options = []
    dc = (Iv(zc[2] - zc[0]), Iv(zc[3] - zc[1]))
    frames = [("u1", T1.u, T2), ("v1", T1.v, T2), ("u2", T2.u, T1), ("v2", T2.v, T1)]
    for name, n, other in frames:
        Hw = (dotn(n, other.u).abs() + dotn(n, other.v).abs()) / 2
        need = Iv(Fr(1, 2)) + Hw
        for sgn, tag in ((1, "+"), (-1, "-")):
            L = Lin(nvar, f"sep {name}{tag}")
            L.add(0, sgn * n[0]).add(1, sgn * n[1]).add(2, -sgn * n[0]).add(3, -sgn * n[1])
            L.set_rhs(dotn(n, dc) * sgn - need)
            options.append((f"{name}{tag}", [L]))
    return ("sep", options)


def poke_sums(tp, T1, T2, nvar, zc):
    """Shared full-band boundaries: K2 p1 + K1 p2 <= G K1 K2 (p_j = poke depth, K_j = a_j c_j)."""
    always = []
    K = [T1.K, T2.K]
    KK = K[0] * K[1]
    shared = []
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
        L = Lin(nvar, f"pokesum {tag}")
        rhs = G * KK
        for j, T in ((0, T1), (1, T2)):
            var = 2 * j + axis
            Ko = K[1 - j]
            const = (Iv(Bv - zc[var]) if sign < 0 else Iv(zc[var] - Bv)) + T.w / 2
            L.add(var, Ko * sign)
            rhs = rhs - Ko * const
        L.set_rhs(rhs)
        always.append(L)
    return always


# ---------------------------------------------------------------- types
def make_type(kind, k=None, r=None):
    """'const' (k, r): kappa == k, both squares in column k's component [ks, (k+1)s+d];
    'switch' r: Q1 in [s, s+a], Q2 in [2s+a, 3s+d], a = a_2 in [d, s] (variable 4)."""
    B = Side("wall") if r == 0 else Side("fixed", r * S)
    Tt = Side("wall") if r == 3 else Side("fixed", (r + 1) * S + D)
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


def var_boxes(tp, T1, T2):
    """Centre ranges implied by fat containment / walls with f >= f_lo (w >= f), derived from the
    sides: lower boundary wall -> 0, fixed -> value, var -> off + d (a >= d); upper boundary
    wall -> V, fixed -> value, var -> off + s (a <= s)."""
    def lo_of(sd):
        return Fr(0) if sd.kind == "wall" else (sd.value if sd.kind == "fixed" else sd.off + D)

    def hi_of(sd):
        return V if sd.kind == "wall" else (sd.value if sd.kind == "fixed" else sd.off + S)

    boxes = []
    for j, T in ((0, T1), (1, T2)):
        sd = tp["sides"][j]
        half = T.f.lo / 2
        boxes.append((lo_of(sd["L"]) + half, hi_of(sd["R"]) - half))
        boxes.append((lo_of(sd["B"]) + half, hi_of(sd["T"]) - half))
    if tp["nvar"] == 5:
        boxes.append((D, S))
    return boxes


def centred(boxes):
    zc = [(lo + hi) / 2 for lo, hi in boxes]
    dboxes = [(lo - c, hi - c) for (lo, hi), c in zip(boxes, zc)]
    return zc, dboxes


# ---------------------------------------------------------------- exact LP (Phase I, Bland)
class LPResult:
    def __init__(self, feasible, point=None, farkas=None, exact=True):
        self.feasible, self.point, self.farkas, self.exact = feasible, point, farkas, exact


def _setup(rows, boxes):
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
    return n, lo, A, b


def _farkas_ok(A, b, y, n):
    comb = [sum(y[i] * A[i][j] for i in range(len(A)) if y[i]) for j in range(n)]
    crhs = sum(y[i] * b[i] for i in range(len(A)) if y[i])
    return all(cj >= 0 for cj in comb) and crhs < 0


def lp_feasible(rows, boxes):
    n, lo, A, b = _setup(rows, boxes)
    m = len(A)
    if all(bi >= 0 for bi in b):
        return LPResult(True, point=list(lo))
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
        if best is None:
            raise RuntimeError("unbounded phase I")
        _pivot(T, obj, basis, best[1], enter)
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
        for coefs, rhs in rows:
            assert sum(c * p for c, p in zip(coefs, point)) <= rhs
        for p, (l, h) in zip(point, boxes):
            assert l <= p <= h
        return LPResult(True, point=point)
    y = [obj[n + i] for i in range(m)]
    assert all(yi >= 0 for yi in y)
    assert _farkas_ok(A, b, y, n)
    return LPResult(False, farkas=y)


def _pivot(T, obj, basis, r, col):
    piv = T[r][col]
    T[r] = [t / piv for t in T[r]]
    Tr = T[r]
    for i in range(len(T)):
        if i != r and T[i][col] != 0:
            fct = T[i][col]
            T[i] = [ti - fct * tr for ti, tr in zip(T[i], Tr)]
    if obj[col] != 0:
        fct = obj[col]
        for jc in range(len(obj)):
            obj[jc] -= fct * Tr[jc]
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
                    T[i] = [ti - f * tr for ti, tr in zip(T[i], Tr)]
        f = obj[col]
        if f != 0.0:
            for jc in range(ncol + 1):
                obj[jc] -= f * Tr[jc]
        basis[r] = col

    pivot(min(range(m), key=lambda i: b[i]), n + m)
    for _ in range(600):
        enter, best = None, -1e-12
        for jc in range(ncol):
            if obj[jc] < best:
                best, enter = obj[jc], jc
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


def lp_feasible_fast(rows, boxes):
    """Infeasible verdicts carry an exactly verified Farkas vector.  Feasible verdicts from the
    float path are marked exact=False and must be confirmed with lp_feasible at the leaves."""
    n, lo, A, b = _setup(rows, boxes)
    mrows = len(rows)
    if all(bi >= 0 for bi in b):
        return LPResult(True, point=list(lo))
    status, data = _lp_float([[float(c) for c in row] for row in A], [float(t) for t in b], n)
    if status == "infeasible":
        for den in (10 ** 12, 10 ** 18):
            y = [Fr(max(0.0, t)).limit_denominator(den) if t > 1e-14 else Fr(0) for t in data]
            comb = [sum(y[i] * A[i][j] for i in range(len(A)) if y[i]) for j in range(n)]
            for j in range(n):
                if comb[j] < 0:
                    y[mrows + j] += -comb[j]
            if _farkas_ok(A, b, y, n):
                return LPResult(False, farkas=y)
    elif status == "feasible":
        return LPResult(True, point=[l + Fr(t) for l, t in zip(lo, data)], exact=False)
    return lp_feasible(rows, boxes)


LP = lp_feasible_fast


def sparse(names, y):
    """Certificate: row name -> multiplier (nonzero only; bound-row multipliers are not stored,
    the verifier minimises over the variable box instead)."""
    out = {}
    for nm, t in zip(names, y):
        if t:
            out[nm] = str(t)
    return out


# ---------------------------------------------------------------- decision on one box
def single_cases(j, T, tp, zc, dboxes):
    nvar = tp["nvar"]
    keep = [2 * j, 2 * j + 1] + ([4] if nvar == 5 else [])
    kb = [dboxes[i] for i in keep]
    always, disj = square_constraints(j, T, tp["sides"][j], nvar, zc)
    leaves = []
    nlp = [0]

    def proj(lins):
        rows = []
        for L in lins:
            coefs, rhs = L.linearize(dboxes)
            assert all(coefs[i] == 0 for i in range(len(coefs)) if i not in keep), L.name
            rows.append(([coefs[i] for i in keep], rhs))
        return rows

    def rec(idx, lins, labels):
        nlp[0] += 1
        rows = proj(lins)
        res = LP(rows, kb)
        if res.feasible and idx == len(disj) and not res.exact:
            res = lp_feasible(rows, kb)
        if not res.feasible:
            return {"F": sparse([L.name for L in lins], res.farkas)}
        if idx == len(disj):
            leaves.append((list(labels), list(lins)))
            return "leaf"
        dname, options = disj[idx]
        return {"split": dname,
                "ch": [rec(idx + 1, lins + opt, labels + [(dname, lab)]) for lab, opt in options]}

    cert = rec(0, list(always), [])
    return leaves, cert, nlp[0]


def decide2(tp, T1, T2):
    """Returns (status, data, stats). status 'infeasible': data = certificate tree;
    'feasible': data = dict(point=[...], labels=[...])."""
    boxes = var_boxes(tp, T1, T2)
    for lo, hi in boxes:
        if lo > hi:
            return "infeasible", {"empty_box": True}, {"lps": 0}
    zc, dboxes = centred(boxes)
    nvar = tp["nvar"]
    stats = {"lps": 0}
    L1, c1, n1 = single_cases(0, T1, tp, zc, dboxes)
    L2, c2, n2 = single_cases(1, T2, tp, zc, dboxes)
    stats["lps"] += n1 + n2
    cert = {"single": [c1, c2], "pairs": []}
    if not L1 or not L2:
        return "infeasible", cert, stats
    extra = poke_sums(tp, T1, T2, nvar, zc)
    sep = pair_disjointness(T1, T2, nvar, zc)
    for lab1, lins1 in L1:
        for lab2, lins2 in L2:
            base = lins1 + lins2 + extra
            rows = [L.linearize(dboxes) for L in base]
            names = [L.name for L in base]
            stats["lps"] += 1
            res = LP(rows, dboxes)
            if not res.feasible:
                cert["pairs"].append({"p": [lab1, lab2], "F": sparse(names, res.farkas)})
                continue
            ch = []
            for lab, lins in sep[1]:
                rows2 = rows + [L.linearize(dboxes) for L in lins]
                names2 = names + [L.name for L in lins]
                stats["lps"] += 1
                r2 = LP(rows2, dboxes)
                if r2.feasible and not r2.exact:
                    r2 = lp_feasible(rows2, dboxes)
                if r2.feasible:
                    return "feasible", {"point": [c + dl for c, dl in zip(zc, r2.point)],
                                        "labels": lab1 + lab2 + [("sep", lab)]}, stats
                ch.append(sparse(names2, r2.farkas))
            cert["pairs"].append({"p": [lab1, lab2], "sep": ch})
    return "infeasible", cert, stats


def breaks_for(tp, point):
    """kappa breakpoints (a1, a2, a3) for myR.py realising the type."""
    if tp["kind"] == "const":
        return {0: (S, S, S), 1: (D, S, S), 2: (D, D, S), 3: (D, D, D)}[tp["k"]]
    return (D, point[4], S)
