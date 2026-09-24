"""fd_core.py -- exact geometry for the si-20 free-disk argument (worker c14-si20-freedisk).

Exact rational arithmetic only (fractions.Fraction).  This module defines
  * the constants of the C14 setting (V, s, d, gamma, iota, eps, sigma0),
  * the occupied cells of the constant hole set H = {(1,1),(2,2)},
  * the W+ core boxes (Fix + W1 + W2 + W+, longest paths of a difference system; own code),
  * the named linear rows of the relaxation (every row is a necessary condition, see PROOF.md).
A row is a triple (coef, rhs, name) meaning   sum_j coef[j] * v_j <= rhs   where coef[j] = (lo, hi) is an
interval that contains the true coefficient (the true coefficient depends on the unknown tilt inside the tilt box)
and rhs is an upper bound valid for every tilt in the box.  Variables: 'X<k><l>','Y<k><l>' (A-square centre =
core centre of cell (k,l)), 'x1','y1','x2','y2' (centres of T1 in cell 0101, T2 in cell 0202).
"""
from fractions import Fraction as F

V = F(11689, 2500)
S = F(3937, 4000)
D = V - 4 * S                 # 3693/5000
GAM = V - 4                   # 1689/2500
IOTA = (1 - S) / 2            # 63/8000
EPS = F(1, 64)
SIG0 = 1 - D / 64
EL = F(7937, 8000)            # live x/y component [EL, ER] of si 20 (C14X W14 bounds)
ER = F(147339, 40000)
MMIN = F(1, 128)
MMAX = F(41422, 100000)
R_RANK = F(54310919, 2 ** 30)  # w(R_RANK) < 5479/5000 (MASTER_LEMMAS; re-checked in fd_checks.py)
W0 = F(5479, 5000)
HOLES = ((1, 1), (2, 2))
CELLS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
assert D == F(3693, 5000) and GAM == F(1689, 2500) and IOTA == F(63, 8000)
assert EL == S + IOTA and ER == 3 * S + D - IOTA


def key(k, l):
    return "%d%d" % (k, l)


# ---------------------------------------------------------------- W+ core boxes (own derivation)
def core_bounds():
    """Return dict cell -> (Pmin, Pmax, Qmin, Qmax) for the core corner (p,q) of each occupied cell, and the list
    of chain rows (a, b, g, axis) meaning coord_b - coord_a >= g (axis 'x': same row, 'y': same column).
    Constraints (all necessary, PROOF.md section 2): Fix ks<=p<=ks+d; W1 iota<=p<=V-s-iota; W+ p>=#occ left,
    p+s<=V-#occ right; W2 and W+ chains p_b - p_a >= max(sigma0, s + n) for occupied a left of b in one row."""
    occ = set(CELLS)
    lo = {}; hi = {}; chains = []
    for axis in ("x", "y"):
        for line in range(4):
            idx = [k for k in range(4) if ((k, line) if axis == "x" else (line, k)) in occ]
            cell = (lambda k: (k, line)) if axis == "x" else (lambda k: (line, k))
            for pos, k in enumerate(idx):
                left = pos; right = len(idx) - 1 - pos
                l0 = max(k * S, IOTA, F(left))
                h0 = min(k * S + D, V - S - IOTA, V - right - S)
                lo[(cell(k), axis)] = l0; hi[(cell(k), axis)] = h0
            gaps = {}
            for i in range(len(idx)):
                for j in range(i + 1, len(idx)):
                    n = j - i - 1
                    g = max(SIG0, S + n)
                    gaps[(idx[i], idx[j])] = g
                    chains.append((cell(idx[i]), cell(idx[j]), g, axis))
            # longest paths (the order of idx is a topological order)
            for j in range(len(idx)):
                for i in range(j):
                    a, b = cell(idx[i]), cell(idx[j])
                    lo[(b, axis)] = max(lo[(b, axis)], lo[(a, axis)] + gaps[(idx[i], idx[j])])
            for i in reversed(range(len(idx))):
                for j in range(i + 1, len(idx)):
                    a, b = cell(idx[i]), cell(idx[j])
                    hi[(a, axis)] = min(hi[(a, axis)], hi[(b, axis)] - gaps[(idx[i], idx[j])])
    out = {}
    for c in CELLS:
        out[c] = (lo[(c, "x")], hi[(c, "x")], lo[(c, "y")], hi[(c, "y")])
        assert out[c][0] <= out[c][1] and out[c][2] <= out[c][3], c
    return out, chains


def centre_box():
    """Boxes of the A-square centres X = p + s/2, Y = q + s/2."""
    cb, chains = core_bounds()
    box = {}
    for c, (p0, p1, q0, q1) in cb.items():
        box["X" + key(*c)] = (p0 + S / 2, p1 + S / 2)
        box["Y" + key(*c)] = (q0 + S / 2, q1 + S / 2)
    return box, chains


if __name__ == "__main__":
    box, chains = centre_box()
    for c in CELLS:
        k = key(*c)
        X, Y = box["X" + k], box["Y" + k]
        print(k, "X in [%.5f, %.5f]  Y in [%.5f, %.5f]" % (float(X[0]), float(X[1]), float(Y[0]), float(Y[1])))
    print(len(chains), "chain rows")


# ---------------------------------------------------------------- interval helpers (exact)
def I(a, b=None):
    a = F(a)
    return (a, a) if b is None else (F(a), F(b))


def iadd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def ineg(p):
    return (-p[1], -p[0])


def imul(p, q):
    ps = (p[0] * q[0], p[0] * q[1], p[1] * q[0], p[1] * q[1])
    return (min(ps), max(ps))


def iscale(k, p):
    k = F(k)
    return (k * p[0], k * p[1]) if k >= 0 else (k * p[1], k * p[0])


# ---------------------------------------------------------------- tilt enclosures
def cm(m):
    return (1 - m * m) / (1 + m * m)


def am(m):
    return 2 * m / (1 + m * m)


def wm(m):
    return (1 - m * m + 2 * m) / (1 + m * m)


def fw(w):
    return w - GAM * (w * w - 1)


SQRT2_HI = F(141421357, 10 ** 8)
SQRT2_LO = F(1414213, 10 ** 6)
assert SQRT2_LO ** 2 < 2 < SQRT2_HI ** 2


class Tilt:
    """Enclosures for a T square with m = tan(t/2) in [m0, m1] (subset of [MMIN, MMAX]) and sign sg.
    t = 2 atan m; cos t = cm(m) exactly, sin t = am(m) exactly.  cm decreasing, am increasing on [0,1];
    w = cm + am increasing on [0, sqrt2-1] and decreasing after (sign of m^2+2m-1); f(w) decreasing on [1, sqrt2]."""

    def __init__(self, m0, m1, sg):
        m0, m1 = F(m0), F(m1)
        assert MMIN <= m0 <= m1 <= MMAX and sg in (1, -1)
        self.m0, self.m1, self.sg = m0, m1, sg
        self.c = (cm(m1), cm(m0))
        self.a = (am(m0), am(m1))
        self.w_lo = min(wm(m0), wm(m1))
        if m1 * m1 + 2 * m1 - 1 <= 0:
            self.w_hi = wm(m1)
        elif m0 * m0 + 2 * m0 - 1 >= 0:
            self.w_hi = wm(m0)
        else:
            self.w_hi = SQRT2_HI
        self.f_lo = fw(min(self.w_hi, SQRT2_HI)) if self.w_hi < SQRT2_HI else fw(SQRT2_HI)
        assert self.w_lo >= 1 and self.f_lo > 0
        sa = iscale(sg, self.a)
        self.u = (self.c, sa)               # (cos t, sg sin t)
        self.v = (ineg(sa), self.c)          # (-sg sin t, cos t)
        # W: lower bound of |cos(sg t - psi)| + |sin(sg t - psi)| over the box and |psi| <= EPS (Lemma S2)
        self.W = self._wlow()

    def _wlow(self):
        e = EPS
        cands = []
        # phi(alpha) = cos alpha + sin alpha on [0, pi/2] is concave; |sg t - psi| lies in [t0 - e, t1 + e]
        # t0 - e > 0 iff tan(t0/2)... decided exactly by comparing t0 > e: t0 = 2 atan m0 > e iff m0 > tan(e/2);
        # we use the sufficient test sin t0 > e (sin t0 = am(m0), sin x <= x) -> t0 > e.
        c0, a0 = cm(self.m0), am(self.m0)
        if a0 > e:
            # phi(t0 - e) = (c0 + a0) cos e + (a0 - c0) sin e >= (c0+a0)(1 - e^2/2) + min(0, (a0-c0) e)
            cands.append((c0 + a0) * (1 - e * e / 2) + min(F(0), (a0 - c0) * e))
        else:
            return F(1)
        c1, a1 = cm(self.m1), am(self.m1)
        # phi(t1 + e) = (c1 + a1) cos e + (c1 - a1) sin e,  t1 + e < pi/2
        cands.append((c1 + a1) * (1 - e * e / 2) + min(F(0), (c1 - a1) * e))
        return max(F(1), min(cands))


def phi_rel_low(T1, T2):
    """lower bound of |cos D| + |sin D| for D = sg1 t1 - sg2 t2 over both tilt boxes (T-T separation)."""
    vals = []
    signs = []
    for m1 in (T1.m0, T1.m1):
        for m2 in (T2.m0, T2.m1):
            c1, a1, c2, a2 = cm(m1), am(m1), cm(m2), am(m2)
            cosD = c1 * c2 + T1.sg * T2.sg * a1 * a2
            sinD = T1.sg * a1 * c2 - T2.sg * c1 * a2
            vals.append(abs(cosD) + abs(sinD))
            signs.append(sinD)
    # D is monotone in each tilt, so its range is spanned by the corner values; |D| < pi/2 so sign(D) = sign(sin D)
    if min(signs) <= 0 <= max(signs):
        return F(1)
    return max(F(1), min(vals))


# ---------------------------------------------------------------- sectors (rational unit vectors)
def unit(t):
    t = F(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


# boundaries tan(phi/2) for phi = 0,15,...,90 deg and interior directions near the bisectors (all rational)
SECT_T = [F(0), F(1317, 10000), F(268, 1000), F(4142, 10000), F(5774, 10000), F(7673, 10000), F(1)]
SECT_B = [F(655, 10000), F(1989, 10000), F(3395, 10000), F(4931, 10000), F(6682, 10000), F(877, 1000)]


def sectors():
    """list of (b, kappa) for the quarter [0, pi/2]: b a unit vector inside the arc [e_j, e_j+1],
    kappa = min(e_j.b, e_j+1.b) (a lower bound of e.b over the arc)."""
    out = []
    for j in range(len(SECT_B)):
        t0, t1, tb = SECT_T[j], SECT_T[j + 1], SECT_B[j]
        assert t0 <= tb <= t1
        e0, e1, b = unit(t0), unit(t1), unit(tb)
        kap = min(e0[0] * b[0] + e0[1] * b[1], e1[0] * b[0] + e1[1] * b[1])
        out.append((b, kap))
    return out


SECTORS = sectors()


def rot90(v, k):
    x, y = v
    for _ in range(k % 4):
        x, y = -y, x
    return (x, y)


# ---------------------------------------------------------------- frames with correlated rotation
class Frame:
    """The TRUE orientation of a square is theta = theta_c + phi with |sin phi| <= smax and cos phi >= cmin,
    where (cc, sc) = (cos theta_c, sin theta_c) are exact rationals.  Edge normals are R_theta e1, R_theta e2."""

    def __init__(self, cc, sc, smax, cmin):
        assert cc * cc + sc * sc == 1 and 0 <= smax < 1 and 0 < cmin <= 1
        self.cc, self.sc, self.smax, self.cmin = F(cc), F(sc), F(smax), F(cmin)

    def rot_c(self, n0):
        return (self.cc * n0[0] - self.sc * n0[1], self.sc * n0[0] + self.cc * n0[1])


# A squares: |psi| <= 1/64 (representative angle); sin|psi| <= 1/64, cos psi >= 1 - psi^2/2 >= 1 - 1/8192
FRAME_A = Frame(1, 0, F(1, 64), 1 - F(1, 8192))


def frame_T(T):
    """frame of a T square with m in [m0, m1], sign sg: theta = sg t, t = 2 atan m in [t0, t1]; theta_c = sg t_c
    with m_c = (m0+m1)/2.  |phi| <= max(t1 - t_c, t_c - t0) (< pi/4), sin/cos of these differences exact."""
    mc = (T.m0 + T.m1) / 2
    c0, a0, c1, a1, cc, ac = cm(T.m0), am(T.m0), cm(T.m1), am(T.m1), cm(mc), am(mc)
    s_hi = a1 * cc - c1 * ac          # sin(t1 - t_c) >= 0
    s_lo = ac * c0 - cc * a0          # sin(t_c - t0) >= 0
    k_hi = c1 * cc + a1 * ac          # cos(t1 - t_c)
    k_lo = cc * c0 + ac * a0          # cos(t_c - t0)
    assert s_hi >= 0 and s_lo >= 0
    return Frame(cc, T.sg * ac, max(s_hi, s_lo), min(k_hi, k_lo))


# ---------------------------------------------------------------- row specs
# An OPTION is a list of row specs (a conjunction).  A disjunction is a list of options; the lemma behind each
# disjunction (PROOF.md) says that in every configuration at least one option holds (all of its rows).
def row(coef, rhs, name):
    return ({k: F(v) for k, v in coef.items() if v != 0}, F(rhs), name)


def rot_row(n0, frame, c0, point, centre, name):
    """SPEC:  (R_theta n0).(point - centre) >= c0  for the TRUE orientation theta of `frame`."""
    return ("rot", (F(n0[0]), F(n0[1])), frame, F(c0), point, centre, name)


def lin_row(coef, rhs, name):
    """SPEC of an exact linear row sum coef_j v_j <= rhs."""
    return ("lin", {k: F(v) for k, v in coef.items()}, F(rhs), name)


def _lin_delta(n, point, centre):
    """linear form n.(point - centre): (coef dict, constant)."""
    coef = {}; const = F(0)
    for comp in (0, 1):
        if isinstance(point[0], str):
            coef[point[comp]] = coef.get(point[comp], F(0)) + n[comp]
        else:
            const += n[comp] * F(point[comp])
        coef[centre[comp]] = coef.get(centre[comp], F(0)) - n[comp]
    return coef, const


def _range(coef, const, box):
    lo = hi = const
    for v, c in coef.items():
        a, b = box[v]
        if c >= 0:
            lo += c * a; hi += c * b
        else:
            lo += c * b; hi += c * a
    return lo, hi


def realise(spec, box):
    """Exact linear row  sum_j a_j v_j <= rhs  implied, on the variable box, by the spec's condition.
    'rot': with n1 = R_theta_c n0, n1p = (-n1y, n1x), X = n1.Delta, Y = n1p.Delta (Delta = point - centre),
    the condition reads cos(phi) X + sin(phi) Y >= c0.  On the box X in [Xl, Xh], Y in [Yl, Yh]:
      cos(phi) X <= X + (1 - cmin) max(0, -Xl)          sin(phi) Y <= smax |Y| <= smax L(Y)
    where L(Y) = Y if Yl >= 0, -Y if Yh <= 0, else the chord of |.| through (Yl,|Yl|), (Yh,|Yh|) (|.| convex).
    Hence  X + smax L(Y) >= c0 - (1 - cmin) max(0, -Xl)."""
    if spec[0] == "lin":
        _, coef, rhs, name = spec
        return row(coef, rhs, name)
    _, n0, fr, c0, point, centre, name = spec
    n1 = fr.rot_c(n0)
    n1p = (-n1[1], n1[0])
    cX, kX = _lin_delta(n1, point, centre)
    cY, kY = _lin_delta(n1p, point, centre)
    Xl, Xh = _range(cX, kX, box)
    Yl, Yh = _range(cY, kY, box)
    if Yl >= 0:
        sl, ic = F(1), F(0)
    elif Yh <= 0:
        sl, ic = F(-1), F(0)
    else:
        sl = (Yh + Yl) / (Yh - Yl)          # chord of |y| between Yl < 0 < Yh
        ic = Yh - sl * Yh
    # X + smax (sl Y + ic) >= c0 - (1-cmin) max(0,-Xl)   ->   -X - smax sl Y <= -c0 + (1-cmin) max(0,-Xl) + smax ic
    coef = {}
    for v, c in cX.items():
        coef[v] = coef.get(v, F(0)) - c
    for v, c in cY.items():
        coef[v] = coef.get(v, F(0)) - fr.smax * sl * c
    const = kX + fr.smax * sl * kY           # constant part of X + smax sl Y
    rhs = -c0 + (1 - fr.cmin) * max(F(0), -Xl) + fr.smax * ic + const
    return row(coef, rhs, name)


def opts_clear(point, rho, frame, centre, tag):
    """dist(point, Q) >= rho for the closed unit square Q with centre `centre` and TRUE frame u = R e1, v = R e2.
    With alpha = u.(point - centre), beta = v.(point - centre) the set {dist >= rho} is covered by the cases
    (Lemma CL, PROOF.md):
      E(g,u): g alpha >= 1/2 + rho, |beta| <= 1/2       E(g,v): g beta >= 1/2 + rho, |alpha| <= 1/2      (4)
      V(sa,sb,j): sa alpha >= 1/2, sb beta >= 1/2, w = (sa alpha - 1/2, sb beta - 1/2) in the cone
                  [e_j, e_j+1] and b_j.w >= rho kap_j                                                  (4k)"""
    h = F(1, 2)
    E1, E2 = (F(1), F(0)), (F(0), F(1))
    out = []
    for nm, a, b in (("u", E1, E2), ("v", E2, E1)):
        for g in (1, -1):
            out.append([rot_row((g * a[0], g * a[1]), frame, h + rho, point, centre, tag + ":E%s%d:0" % (nm, g)),
                        rot_row((-b[0], -b[1]), frame, -h, point, centre, tag + ":E%s%d:1" % (nm, g)),
                        rot_row((b[0], b[1]), frame, -h, point, centre, tag + ":E%s%d:2" % (nm, g))])
    for sa in (1, -1):
        for sb in (1, -1):
            for j, (bj, kap) in enumerate(SECTORS):
                e0 = unit(SECT_T[j]); e1 = unit(SECT_T[j + 1])
                nm = tag + ":V%d%d_%d" % (sa, sb, j)
                # alpha = n.(..) with n0 = e1 (frame), beta with n0 = e2; combinations are rotated consistently
                out.append([
                    rot_row((sa, 0), frame, h, point, centre, nm + ":0"),
                    rot_row((0, sb), frame, h, point, centre, nm + ":1"),
                    rot_row((-e0[1] * sa, e0[0] * sb), frame, (e0[0] - e0[1]) / 2, point, centre, nm + ":2"),
                    rot_row((e1[1] * sa, -e1[0] * sb), frame, (e1[1] - e1[0]) / 2, point, centre, nm + ":3"),
                    rot_row((bj[0] * sa, bj[1] * sb), frame, (bj[0] + bj[1]) / 2 + rho * kap, point, centre, nm + ":4")])
    return out


FRAME_0 = Frame(1, 0, 0, 1)      # exact axis frame (no rotation uncertainty) for circle cones


def opts_circle(point, centre, radius, tag):
    """|point - centre| >= radius: cases = 24 cones of 15 degrees with the tangent row."""
    out = []
    for q in range(4):
        for j, (b0, kap) in enumerate(SECTORS):
            b = rot90(b0, q); e0 = rot90(unit(SECT_T[j]), q); e1 = rot90(unit(SECT_T[j + 1]), q)
            nm = tag + ":C%d_%d" % (q, j)
            out.append([rot_row((-e0[1], e0[0]), FRAME_0, 0, point, centre, nm + ":0"),
                        rot_row((e1[1], -e1[0]), FRAME_0, 0, point, centre, nm + ":1"),
                        rot_row(b, FRAME_0, radius * kap, point, centre, nm + ":2")])
    return out


def opts_sat(z1, fr1, z2, fr2, K, tag):
    """SAT for two closed squares with disjoint interiors: for some edge normal n of either square and g = +-1,
    g n.(z2 - z1) >= K, with K <= 1/2 + (support half-width of the other square along n)."""
    out = []
    for nm, fr, e in (("a1", fr1, (1, 0)), ("b1", fr1, (0, 1)), ("a2", fr2, (1, 0)), ("b2", fr2, (0, 1))):
        for g in (1, -1):
            out.append([rot_row((g * e[0], g * e[1]), fr, K, z2, z1, tag + ":%s%d" % (nm, g))])
    return out


def base_problem(P, rho, tilts, mode, cells=None, ts=(1, 2), extra=None, boxfix=None):
    """Return (box, base_specs, disj) for a disk of radius rho about the fixed point P, restricted to the
    cluster: A squares of `cells` (default all 14) and T squares in `ts`.  Dropping squares or disjunctions
    only weakens the system, so infeasibility of the cluster system excludes the disk centre.
    tilts: None (tilt-free: each T_i replaced by its inscribed disk, valid for every tilt and sign) or a dict
    i -> Tilt.  mode: set of optional families ('aa' = S1/SAT on diagonal-neighbour A pairs)."""
    if P is not None:
        P = (F(P[0]), F(P[1])); rho = F(rho)
    cells = list(CELLS) if cells is None else [tuple(c) for c in cells]
    cset = set(cells)
    fullbox, chains = centre_box()
    if boxfix:
        # tightened centre bounds, each justified by a verified box lemma (fd_verify checks the justification)
        for var, (lo, hi) in boxfix.items():
            a, b = fullbox[var]
            fullbox[var] = (max(a, F(lo)), min(b, F(hi)))
    box = {}
    for c in cells:
        k = key(*c)
        box["X" + k] = fullbox["X" + k]; box["Y" + k] = fullbox["Y" + k]
    base = []
    for (a, b, g, axis) in chains:
        if a in cset and b in cset:
            va = ("X" if axis == "x" else "Y") + key(*a)
            vb = ("X" if axis == "x" else "Y") + key(*b)
            base.append(lin_row({va: 1, vb: -1}, -g, "ch:%s:%s:%s" % (axis, key(*a), key(*b))))
    for i in ts:
        if tilts is None:
            wlo = F(1); flo = fw(SQRT2_HI)
        else:
            wlo = tilts[i].w_lo; flo = tilts[i].f_lo
        if i == 1:
            lo_ = max(wlo / 2, EL + flo / 2); hi_ = min(V - wlo / 2, 2 * S + D - flo / 2)
        else:
            lo_ = max(wlo / 2, 2 * S + flo / 2); hi_ = min(V - wlo / 2, ER - flo / 2)
        box["x%d" % i] = (lo_, hi_); box["y%d" % i] = (lo_, hi_)
    for (var, op, val) in (extra or []):
        # extra hypothesis rows of a box lemma: var >= val  or  var <= val
        if op == ">=":
            base.append(lin_row({var: -1}, -F(val), "ex:%s>=%s" % (var, val)))
        else:
            base.append(lin_row({var: 1}, F(val), "ex:%s<=%s" % (var, val)))
    disj = {}
    if P is not None:
        for c in cells:
            k = key(*c)
            disj["dk:A:" + k] = opts_clear(P, rho, FRAME_A, ("X" + k, "Y" + k), "dk:A:" + k)
    zs = {1: ("x1", "y1"), 2: ("x2", "y2")}
    frames = {}
    for i in ts:
        if tilts is None:
            if P is not None:
                disj["dk:Z:%d" % i] = opts_circle(P, zs[i], F(1, 2) + rho, "dk:Z:%d" % i)
            for c in cells:
                k = key(*c)
                disj["tz:%d:%s" % (i, k)] = opts_clear(zs[i], F(1, 2), FRAME_A, ("X" + k, "Y" + k), "tz:%d:%s" % (i, k))
        else:
            T = tilts[i]
            frames[i] = frame_T(T)
            if P is not None:
                disj["dk:T:%d" % i] = opts_clear(P, rho, frames[i], zs[i], "dk:T:%d" % i)
            K = (1 + T.W) / 2
            for c in cells:
                k = key(*c)
                disj["tc:%d:%s" % (i, k)] = opts_sat(zs[i], frames[i], ("X" + k, "Y" + k), FRAME_A, K, "tc:%d:%s" % (i, k))
    if len(ts) == 2:
        if tilts is None:
            disj["zz"] = opts_circle(zs[2], zs[1], F(1), "zz")
        else:
            disj["tt"] = opts_sat(zs[1], frames[1], zs[2], frames[2],
                                  F(1, 2) + phi_rel_low(tilts[1], tilts[2]) / 2, "tt")
    if "aa" in mode:
        for (k, l) in cells:
            for (k2, l2) in cells:
                if abs(k2 - k) == 1 and abs(l2 - l) == 1 and (k, l) < (k2, l2):
                    ka, kb = key(k, l), key(k2, l2)
                    disj["aa:%s:%s" % (ka, kb)] = opts_sat(("X" + ka, "Y" + ka), FRAME_A, ("X" + kb, "Y" + kb), FRAME_A, F(1), "aa:%s:%s" % (ka, kb))
    return box, base, disj


# ---------------------------------------------------------------- float mirror of realise (generator only)
_FCACHE = {}


def realise_f(spec, fbox):
    """FLOAT mirror of realise (discovery side only; never used in a decision of the verifier).
    Returns (list of (var, coef) floats, rhs float, name)."""
    if spec[0] == "lin":
        _, coef, rhs, name = spec
        return ([(k, float(v)) for k, v in coef.items() if v != 0], float(rhs), name)
    key_ = id(spec)
    pre = _FCACHE.get(key_)
    if pre is None:
        _, n0, fr, c0, point, centre, name = spec
        n1 = fr.rot_c(n0)
        n1p = (-n1[1], n1[0])
        cX, kX = _lin_delta(n1, point, centre)
        cY, kY = _lin_delta(n1p, point, centre)
        pre = ([(k, float(v)) for k, v in cX.items()], float(kX), [(k, float(v)) for k, v in cY.items()], float(kY),
               float(fr.smax), float(1 - fr.cmin), float(c0), name, spec)
        _FCACHE[key_] = pre
    cX, kX, cY, kY, smax, omc, c0, name, _ = pre

    def rng(cs, k):
        lo = hi = k
        for v, c in cs:
            a, b = fbox[v]
            if c >= 0:
                lo += c * a; hi += c * b
            else:
                lo += c * b; hi += c * a
        return lo, hi
    Xl, _ = rng(cX, kX)
    Yl, Yh = rng(cY, kY)
    if Yl >= 0:
        sl, ic = 1.0, 0.0
    elif Yh <= 0:
        sl, ic = -1.0, 0.0
    else:
        sl = (Yh + Yl) / (Yh - Yl); ic = Yh - sl * Yh
    coef = {}
    for v, c in cX:
        coef[v] = coef.get(v, 0.0) - c
    for v, c in cY:
        coef[v] = coef.get(v, 0.0) - smax * sl * c
    rhs = -c0 + omc * max(0.0, -Xl) + smax * ic + kX + smax * sl * kY
    return (list(coef.items()), rhs, name)
