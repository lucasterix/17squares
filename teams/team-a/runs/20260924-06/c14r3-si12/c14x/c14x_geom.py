"""c14x_geom.py -- exact interval rows of the typed relaxation R14 ^ X14 over tilt
boxes (producer code path; the verifier c14x_verify.py re-derives every row with
its own code and imports nothing from here).

Variables: centres z = (x_0, y_0, x_1, y_1, ...) of the T squares, used in the
CENTRED form delta = z - zeta, zeta = centre of the variable box Z.
A row is  sum_j C_j delta_j <= rho  with interval coefficients C_j and interval
rho; it is a NECESSARY condition: for the actual tilts in the box and the
actual centres, the true coefficients and right-hand side lie in the intervals
and the true inequality holds (proofs of direction: C14X.md section 3).

Row families (names are canonical; the verifier regenerates rows from names):
  base  : implicit in Z (container and fat containment, weakest over the box)
  TT    : 'tt:i:j:o:k:g'   o in {i,j} owner, k in {u,v}, g in {+1,-1}
  TC    : 'tc:i:KL:opt'    opt in {xr,xl,yu,yd,u+,u-,v+,v-}  (core KL)
  POKE  : 'pk:i:S:opt'     S in {L,R,B,T}, opt 'np' or 'm0'..'m4'
          (option m has three rows 'pk:i:S:m:p', ':lo', ':hi')
"""
from fractions import Fraction as F
from c14x_common import V, S, D, GAMMA, SQ2_HI

MMAX = F(41422, 100000)          # > sqrt2 - 1 (checked below)
assert MMAX * MMAX + 2 * MMAX - 1 > 0
MMIN = F(1, 128)                  # tan(1/128) > 1/128: every tilt > 1/64 has m > MMIN


class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        assert self.lo <= self.hi, (lo, hi)

    def __add__(self, o):
        if not isinstance(o, Iv):
            return Iv(self.lo + o, self.hi + o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-o if isinstance(o, Iv) else -o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Iv):
            return Iv(self.lo * o, self.hi * o) if o >= 0 else Iv(self.hi * o, self.lo * o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(p), max(p))

    __rmul__ = __mul__

    def abs(self):
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return Iv(F(0), max(-self.lo, self.hi))

    def mag(self):
        return max(abs(self.lo), abs(self.hi))

    def __repr__(self):
        return f"[{float(self.lo):.6g},{float(self.hi):.6g}]"


def c_of(m):
    return (1 - m * m) / (1 + m * m)


def a_of(m):
    return 2 * m / (1 + m * m)


def w_of(m):
    return c_of(m) + a_of(m)


def f_of_w(w):
    return w - GAMMA * (w * w - 1)


class Tilt:
    """enclosures for a tilt box m in [m0, m1] (0 <= m0 <= m1 <= MMAX) and sign sg."""

    def __init__(self, m0, m1, sg):
        m0, m1 = F(m0), F(m1)
        assert 0 <= m0 <= m1 <= MMAX and sg in (1, -1)
        self.m0, self.m1, self.sg = m0, m1, sg
        self.c = Iv(c_of(m1), c_of(m0))          # c decreasing in m on [0,1]
        self.a = Iv(a_of(m0), a_of(m1))          # a increasing in m on [0,1]
        wl = min(w_of(m0), w_of(m1))             # w unimodal, max at sqrt2-1
        if m1 * m1 + 2 * m1 - 1 <= 0:
            wh = w_of(m1)
        elif m0 * m0 + 2 * m0 - 1 >= 0:
            wh = w_of(m0)
        else:
            wh = SQ2_HI
        self.w = Iv(wl, wh)
        self.f = Iv(f_of_w(wh), f_of_w(wl))      # f decreasing in w on [1, sqrt2]
        sa = self.a * sg
        self.u = (self.c, sa)
        self.v = (-sa, self.c)

    def side_normals(self, side):
        """(n_low, n_high) outward normals of the two edges at the extreme vertex
        of the given side (L,R: low/high in y; B,T: low/high in x)."""
        u, v = self.u, self.v
        neg = lambda p: (-p[0], -p[1])
        if self.sg > 0:
            tab = {"L": (neg(u), v), "R": (neg(v), u), "B": (neg(u), neg(v)), "T": (v, u)}
        else:
            tab = {"L": (neg(v), neg(u)), "R": (u, v), "B": (neg(v), u), "T": (neg(u), v)}
        return tab[side]


def label_bounds(l, h, lab, bands, T):
    """sub-label of a fat interval inside a component containing the two hole
    bands C_k, C_{k+1} (bands = ([k, k+1],)):  label k   : A misses C_{k+1}
    => x + f/2 <= (k+1)s + d ;  label k+1 : A misses C_k => x - f/2 >= (k+1)s ;
    label 'B': A meets both => x - f/2 <= (k+1)s and x + f/2 >= (k+1)s + d.
    Bounds are the weakest over the tilt box.  (Proof: C14X.md section 3.)"""
    if lab == "*":
        return l, h
    if lab[0] == "e":
        # generalised label e<j><j2>: A meets exactly the bands C_j..C_j2 (j2 in {j, j+1})
        j, j2 = int(lab[1]), int(lab[2])
        (bl,) = bands
        assert j in bl and j2 in bl and j2 in (j, j + 1)
        if j >= 1:
            l = max(l, j * S + T.f.lo / 2)                 # misses C_{j-1}: x - f/2 >= js
        if j2 <= 2:
            h = min(h, (j2 + 1) * S + D - T.f.lo / 2)      # misses C_{j2+1}: x + f/2 <= (j2+1)s + d
        h = min(h, (j + 1) * S + T.f.hi / 2)               # meets C_j: x - f/2 <= (j+1)s
        l = max(l, j2 * S + D - T.f.hi / 2)                # meets C_j2: x + f/2 >= j2 s + d
        return l, h
    (bl,) = bands
    assert len(bl) == 2 and bl[1] == bl[0] + 1
    k = bl[0]
    g = (k + 1) * S                       # left end of the gap G_{k+1} between the bands
    if lab == str(k):
        h = min(h, g + D - T.f.lo / 2)
    elif lab == str(k + 1):
        l = max(l, g + T.f.lo / 2)
    elif lab == "B":
        h = min(h, g + T.f.hi / 2)
        l = max(l, g + D - T.f.hi / 2)
    else:
        raise ValueError(lab)
    return l, h


def dot(n, p):
    return n[0] * p[0] + n[1] * p[1]


class Problem:
    """one relaxation instance: structure st (from w14_struct.json, exact strings),
    regions [(ix, iy)] (indices into live components), tilts [Tilt]."""

    def __init__(self, comps_x, comps_y, cores, regions, tilts, zsplits=(), coupled=False):
        """zsplits: sequence of (var j, value c, side) restricting the variable box:
        side 'lo' means z_j <= c, 'hi' means z_j >= c (a spatial branch; always a
        valid case split of any configuration)."""
        self.N = len(tilts)
        self.coupled = coupled
        self.ckeys = sorted(cores) if coupled else []
        self.cvar = {k: 2 * len(tilts) + 2 * q for q, k in enumerate(self.ckeys)}
        self.n = 2 * self.N + 2 * len(self.ckeys)
        self.T = tilts
        self.regions = regions
        self.cx, self.cy = comps_x, comps_y
        self.cores = cores                      # key -> (cxl, cxh, cyl, cyh) centre box
        # variable box Z (weakest container / fat bounds over the box)
        lo, hi = [], []
        self.ends = []
        for i, reg in enumerate(regions):
            if len(reg) == 2:
                ix, iy = reg
                lx = ly = "*"
            else:
                ix, lx, iy, ly = reg
            T = tilts[i]
            for (el, eh), lab, bands in ((comps_x[ix][:2], lx, comps_x[ix][2:]), (comps_y[iy][:2], ly, comps_y[iy][2:])):
                l = T.w.lo / 2
                h = V - T.w.lo / 2
                if el > 0:
                    l = max(l, el + T.f.lo / 2)
                if eh < V:
                    h = min(h, eh - T.f.lo / 2)
                l, h = label_bounds(l, h, lab, bands, T)
                lo.append(l)
                hi.append(h)
            self.ends.append((comps_x[ix][:2], comps_y[iy][:2]))
        for k in self.ckeys:                       # coupled mode: core centre variables in their W14 boxes
            cxl, cxh, cyl, cyh = cores[k]
            lo += [cxl, cyl]
            hi += [cxh, cyh]
        for (j, c, side) in zsplits:
            if side == "lo":
                hi[j] = min(hi[j], c)
            else:
                lo[j] = max(lo[j], c)
        self.base_lo, self.base_hi = None, None
        self.Zlo, self.Zhi = lo, hi
        self.empty = any(l > h for l, h in zip(lo, hi))
        if not self.empty:
            self.zeta = [(l + h) / 2 for l, h in zip(lo, hi)]
            self.hw = [(h - l) / 2 for l, h in zip(lo, hi)]
        self._build()

    # ---- row construction: row = (dict var->Iv, Iv rho) in centred variables
    def _row(self, terms, P_minus_K):
        """terms: list of (var, Iv coef); the row is sum coef*z_var <= R where
        R is given as a function of the centre: we pass rho already centred."""
        return (dict(terms), P_minus_K)

    def axis_row(self, var, sign, bound):
        """sign*z_var <= bound (bound an Iv), centred: sign*delta <= bound - sign*zeta"""
        return ({var: Iv(F(sign))}, bound - sign * self.zeta[var])

    def normal_row(self, i, n, P, K):
        """n.z_i <= n.P - K, i.e. n.(delta_i) <= n.(P - zeta_i) - K ; P exact point"""
        X, Y = 2 * i, 2 * i + 1
        d = (P[0] - self.zeta[X], P[1] - self.zeta[Y])
        return ({X: n[0], Y: n[1]}, dot(n, d) - K)

    def _build(self):
        self.disj = []                            # list of (name, [(optname, [(rowname,row)])])
        self.base = []                            # always-valid rows (coupled mode): W2 chains
        if self.empty:
            return
        if self.coupled:
            self._chains()
        for i in range(self.N):
            self._pokes(i)
        for i in range(self.N):
            for j in range(i + 1, self.N):
                self._tt(i, j)
        for i in range(self.N):
            for key in sorted(self.cores):
                self._tc(i, key)
        # [c14-orbit20 change] strengthened families (o20_strong.py; empty unless C14X_STRONG is set)
        if self.coupled:
            import o20_strong
            o20_strong.add_rows(self)

    def _chains(self):
        """W2 between two cores whose centre boxes guarantee |dY| <= d and whose X boxes are
        ordered (X_a <= X_b always): then X_b - X_a >= sigma0.  Transposed likewise."""
        sig0 = 1 - D / 64
        ks = self.ckeys
        for a in ks:
            for b in ks:
                if a == b:
                    continue
                A, B = self.cores[a], self.cores[b]
                for ax in (0, 1):
                    o = 1 - ax
                    lo_a, hi_a = A[2 * ax], A[2 * ax + 1]
                    lo_b, hi_b = B[2 * ax], B[2 * ax + 1]
                    olo = min(A[2 * o], B[2 * o])
                    ohi = max(A[2 * o + 1], B[2 * o + 1])
                    if ohi - olo <= D and hi_a <= lo_b:
                        va, vb = self.cvar[a] + ax, self.cvar[b] + ax
                        # v_a - v_b <= -sigma0  (centred)
                        rho = Iv(-sig0 - self.zeta[va] + self.zeta[vb])
                        self.base.append((f"ch:{'xy'[ax]}:{a}:{b}", ({va: Iv(F(1)), vb: Iv(F(-1))}, rho)))

    def covering(self, E, axis, side):
        """cores guaranteed to cover the lines just outside the end E (the adjacent X4/Y4
        interval), sorted along the other axis; None unless exactly four with disjoint
        ordered boxes."""
        hs = S / 2
        out = []
        for k in self.ckeys:
            cxl, cxh, cyl, cyh = self.cores[k]
            lo, hi = (cxl, cxh) if axis == "x" else (cyl, cyh)
            # guaranteed coverage (hi - s/2, lo + s/2) of the open core range
            a, b = hi - hs, lo + hs
            if side in ("L", "B"):
                ok = a < E <= b
            else:
                ok = a <= E < b
            if ok:
                out.append(k)
        if len(out) != 4:
            return None
        oi = 2 if axis == "x" else 0
        out.sort(key=lambda k: self.cores[k][oi])
        for p, q in zip(out, out[1:]):
            if not self.cores[p][oi + 1] <= self.cores[q][oi]:
                return None
        return out

    def _pokes(self, i):
        T = self.T[i]
        (xl, xh), (yl, yh) = self.ends[i]
        X, Y = 2 * i, 2 * i + 1
        for side, E in (("L", xl), ("R", xh), ("B", yl), ("T", yh)):
            if E <= 0 or E >= V:
                continue
            nlo, nhi = T.side_normals(side)
            opts = []
            if side == "L":
                npr = self.axis_row(X, -1, -E - T.w * F(1, 2))       # x - w/2 >= E
                pk = self.axis_row(X, 1, E + T.w * F(1, 2))          # x - w/2 <= E
                pts = lambda m: ((E, m), (E, m + GAMMA))
            elif side == "R":
                npr = self.axis_row(X, 1, E - T.w * F(1, 2))
                pk = self.axis_row(X, -1, -E + T.w * F(1, 2))
                pts = lambda m: ((E, m), (E, m + GAMMA))
            elif side == "B":
                npr = self.axis_row(Y, -1, -E - T.w * F(1, 2))
                pk = self.axis_row(Y, 1, E + T.w * F(1, 2))
                pts = lambda m: ((m, E), (m + GAMMA, E))
            else:
                npr = self.axis_row(Y, 1, E - T.w * F(1, 2))
                pk = self.axis_row(Y, -1, -E + T.w * F(1, 2))
                pts = lambda m: ((m, E), (m + GAMMA, E))
            name = f"pk:{i}:{side}"
            opts.append(("np", [(name + ":np", npr)]))
            cov = self.covering(E, "x" if side in "LR" else "y", side) if self.coupled else None
            for m in range(5):
                p1, p2 = pts(m)
                r1 = self.normal_row(i, nlo, p1, F(1, 2))
                r2 = self.normal_row(i, nhi, p2, F(1, 2))
                rows = [(name + f":m{m}:p", pk), (name + f":m{m}:lo", r1), (name + f":m{m}:hi", r2)]
                if cov is not None:
                    if m >= 1:
                        rows.append((name + f":m{m}:lc", self.linked_row(i, nlo, side, E, cov[m - 1], +1)))
                    if m <= 3:
                        rows.append((name + f":m{m}:hc", self.linked_row(i, nhi, side, E, cov[m], -1)))
                opts.append((f"m{m}", rows))
            self.disj.append((name, opts))

    def linked_row(self, i, n, side, E, key, sgn):
        """the point P = (E, Y_c + sgn*s/2) (sides L,R) or (X_c + sgn*s/2, E) (B,T) lies outside
        T_i across the edge with outward normal n: n.(P - z_i) >= 1/2.  Centred:
        n.delta_i - n_t * delta_c <= n.(Pc - zeta_i) - 1/2, Pc the point at the centre zeta_c."""
        X, Y = 2 * i, 2 * i + 1
        hs = S / 2
        if side in "LR":
            vc = self.cvar[key] + 1
            Pc = (E, self.zeta[vc] + sgn * hs)
            coef = {X: n[0], Y: n[1], vc: -n[1]}
        else:
            vc = self.cvar[key]
            Pc = (self.zeta[vc] + sgn * hs, E)
            coef = {X: n[0], Y: n[1], vc: -n[0]}
        d = (Pc[0] - self.zeta[X], Pc[1] - self.zeta[Y])
        return (coef, dot(n, d) - F(1, 2))

    def _tt(self, i, j):
        Ti, Tj = self.T[i], self.T[j]
        opts = []
        Xi, Yi, Xj, Yj = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        dz = (self.zeta[Xj] - self.zeta[Xi], self.zeta[Yj] - self.zeta[Yi])
        for o, To, Tother in ((i, Ti, Tj), (j, Tj, Ti)):
            for kname, n in (("u", To.u), ("v", To.v)):
                K = F(1, 2) + (dot(n, Tother.u).abs() + dot(n, Tother.v).abs()) * F(1, 2)
                for g in (1, -1):
                    # g*n.(z_j - z_i) >= K   <=>   -g n.dj + g n.di <= -K + g n.(zeta_j - zeta_i)
                    coef = {Xj: n[0] * (-g), Yj: n[1] * (-g), Xi: n[0] * g, Yi: n[1] * g}
                    rho = dot(n, dz) * g - K
                    opts.append((f"{o}{kname}{'+' if g > 0 else '-'}", [(f"tt:{i}:{j}:{o}{kname}{g:+d}", (coef, rho))]))
        self.disj.append((f"tt:{i}:{j}", opts))

    def _tc(self, i, key):
        T = self.T[i]
        cxl, cxh, cyl, cyh = self.cores[key]
        X, Y = 2 * i, 2 * i + 1
        hs = S / 2
        # quick relevance filter (sound: dropping a disjunction only weakens the relaxation)
        if (self.Zlo[X] - T.w.hi / 2 >= cxh + hs or self.Zhi[X] + T.w.hi / 2 <= cxl - hs or
                self.Zlo[Y] - T.w.hi / 2 >= cyh + hs or self.Zhi[Y] + T.w.hi / 2 <= cyl - hs):
            return
        hw = T.w * F(1, 2)
        if self.coupled:
            self._tc_coupled(i, key)
            return
        opts = [
            ("xr", self.axis_row(X, -1, -(cxl + hs) - hw)),      # x - w/2 >= cx + s/2
            ("xl", self.axis_row(X, 1, (cxh - hs) - hw)),        # x + w/2 <= cx - s/2
            ("yu", self.axis_row(Y, -1, -(cyl + hs) - hw)),
            ("yd", self.axis_row(Y, 1, (cyh - hs) - hw)),
        ]
        K = F(1, 2) + T.w * hs                                   # 1/2 + s w/2
        zx, zy = self.zeta[X], self.zeta[Y]
        for kname, n in (("u", T.u), ("v", T.v)):
            dx = Iv(cxl - zx, cxh - zx)
            dy = Iv(cyl - zy, cyh - zy)
            prod = n[0] * dx + n[1] * dy                         # n.(c - zeta) over the box
            # core on +n side: n.c - n.z >= K  =>  n.delta <= max n.(c - zeta) - K
            opts.append((kname + "+", ({X: n[0], Y: n[1]}, Iv(prod.hi) - K)))
            # core on -n side: n.z - n.c >= K  =>  -n.delta <= -min n.(c-zeta) - K
            opts.append((kname + "-", ({X: -n[0], Y: -n[1]}, Iv(-prod.lo) - K)))
        name = f"tc:{i}:{key}"
        self.disj.append((name, [(o, [(name + ":" + o, r)]) for o, r in opts]))


def _tc_coupled_impl(self, i, key):
    T = self.T[i]
    X, Y = 2 * i, 2 * i + 1
    CX, CY = self.cvar[key], self.cvar[key] + 1
    hs = S / 2
    K1 = (T.w + S) * F(1, 2)                                   # (w + s)/2
    z = self.zeta
    one = Iv(F(1))
    m1 = Iv(F(-1))
    opts = [
        # x_i - X_c >= (w+s)/2
        ("xr", ({X: m1, CX: one}, -K1 + (z[X] - z[CX]))),
        # X_c - x_i >= (w+s)/2
        ("xl", ({X: one, CX: m1}, -K1 - (z[X] - z[CX]))),
        ("yu", ({Y: m1, CY: one}, -K1 + (z[Y] - z[CY]))),
        ("yd", ({Y: one, CY: m1}, -K1 - (z[Y] - z[CY]))),
    ]
    K = F(1, 2) + T.w * hs
    dz = (z[X] - z[CX], z[Y] - z[CY])
    for kname, n in (("u", T.u), ("v", T.v)):
        # core on +n side: n.(C - z_i) >= K  ->  n.d_i - n.d_c <= -K - n.(zeta_i - zeta_c)
        opts.append((kname + "+", ({X: n[0], Y: n[1], CX: -n[0], CY: -n[1]}, -K - dot(n, dz))))
        # core on -n side: n.(z_i - C) >= K  ->  -n.d_i + n.d_c <= -K + n.(zeta_i - zeta_c)
        opts.append((kname + "-", ({X: -n[0], Y: -n[1], CX: n[0], CY: n[1]}, -K + dot(n, dz))))
    name = f"tc:{i}:{key}"
    self.disj.append((name, [(o, [(name + ":" + o, r)]) for o, r in opts]))


Problem._tc_coupled = _tc_coupled_impl


def farkas_exact(rows_with_y, hw):
    """exact check: rows (coef dict, rho Iv) with multipliers y >= 0 (Fractions).
    Returns the exact margin  -( sum y rho.hi + sum_j max|S_j| hw_j ); > 0 certifies."""
    S_lo = {}
    S_hi = {}
    rhs = F(0)
    for (coef, rho), y in rows_with_y:
        if y == 0:
            continue
        assert y > 0
        rhs += y * rho.hi
        for j, c in coef.items():
            S_lo[j] = S_lo.get(j, F(0)) + y * c.lo
            S_hi[j] = S_hi.get(j, F(0)) + y * c.hi
    slack = F(0)
    for j in S_lo:
        slack += max(abs(S_lo[j]), abs(S_hi[j])) * hw[j]
    return -(rhs + slack)
