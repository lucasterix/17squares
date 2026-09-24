"""xa_geom.py -- auditor's OWN exact geometry for the si-20 free-disk certificate (xaudit-c14-si20-freedisk).

Written from the auditor's own derivations (REPORT.md section 2); it does NOT import any producer module.
Only fractions.Fraction / int arithmetic.  Row names follow the producer's naming convention so that the
certificate multipliers (which are keyed by row name) can be matched; the rows themselves are rebuilt here
from first principles.

Conventions.  A row spec is either
  ('L', {var: coef}, rhs, name)                    exact linear row   sum coef*v <= rhs
  ('R', n0, frame, c0, point, centre, name)        condition (R_theta n0).(point - centre) >= c0 for the TRUE
                                                   orientation theta of the frame (unknown inside the frame).
A frame is (cc, sc, smax, omc): theta = theta_c + phi, cos theta_c = cc, sin theta_c = sc (exact rationals with
cc^2+sc^2 = 1), |sin phi| <= smax, 1 - cos phi <= omc.
"""
from fractions import Fraction as Fr

if not __debug__:
    raise SystemExit("refusing to run with python -O")

# ------------------------------------------------------------------ constants (definitions of PROOF.md s.0)
V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
eps = Fr(1, 64)
sig0 = 1 - d / 64
EL = s + iota
ER = 3 * s + d - iota
MMIN = Fr(1, 128)
MMAX = Fr(41422, 100000)
RR = Fr(54310919, 2 ** 30)
W0 = Fr(5479, 5000)
LAM = EL + Fr(1843, 5000)
S2HI = Fr(141421357, 10 ** 8)           # > sqrt 2 (checked below)
HOLES = frozenset({(1, 1), (2, 2)})
OCC = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
assert S2HI * S2HI > 2
assert d == Fr(3693, 5000) and gam == Fr(1689, 2500) and iota == Fr(63, 8000)


def nm(c):
    return "%d%d" % c


# ------------------------------------------------------------------ W+ boxes (own: Bellman-Ford to a fixpoint)
def wplus():
    """Implied bounds for the core corners p (x) and q (y) of the 14 occupied cells from:
    Fix  ks <= p <= ks+d;  W1  iota <= p <= V-s-iota;  W+ walls  p >= #occ left in the row, p+s <= V-#occ right;
    chains (same row, a left of b, n occupied strictly between)  p_b - p_a >= max(sig0, s+n).
    Same for q along columns.  Returns (lo, hi, chains) with keys ('x',cell) / ('y',cell)."""
    lo, hi, chains = {}, {}, []
    for ax in "xy":
        for c in OCC:
            k = c[0] if ax == "x" else c[1]
            same = [e for e in OCC if (e[1] == c[1] if ax == "x" else e[0] == c[0])]
            kk = lambda e: e[0] if ax == "x" else e[1]
            nleft = sum(1 for e in same if kk(e) < k)
            nright = sum(1 for e in same if kk(e) > k)
            lo[(ax, c)] = max(k * s, iota, Fr(nleft))
            hi[(ax, c)] = min(k * s + d, V - s - iota, V - s - nright)
        for a in OCC:
            for b in OCC:
                if ax == "x" and a[1] == b[1] and a[0] < b[0]:
                    n = sum(1 for e in OCC if e[1] == a[1] and a[0] < e[0] < b[0])
                elif ax == "y" and a[0] == b[0] and a[1] < b[1]:
                    n = sum(1 for e in OCC if e[0] == a[0] and a[1] < e[1] < b[1])
                else:
                    continue
                chains.append((ax, a, b, max(sig0, s + n)))
    changed = True
    it = 0
    while changed:
        changed = False
        it += 1
        assert it < 100
        for ax, a, b, g in chains:
            if lo[(ax, a)] + g > lo[(ax, b)]:
                lo[(ax, b)] = lo[(ax, a)] + g; changed = True
            if hi[(ax, b)] - g < hi[(ax, a)]:
                hi[(ax, a)] = hi[(ax, b)] - g; changed = True
    for key in lo:
        assert lo[key] <= hi[key], key
    return lo, hi, chains


WLO, WHI, CHAINS = wplus()


def centre_boxes():
    box = {}
    for c in OCC:
        box["X" + nm(c)] = (WLO[("x", c)] + s / 2, WHI[("x", c)] + s / 2)
        box["Y" + nm(c)] = (WLO[("y", c)] + s / 2, WHI[("y", c)] + s / 2)
    return box


CBOX = centre_boxes()


# ------------------------------------------------------------------ tilt enclosures (m = tan(t/2))
def cosm(m):
    return (1 - m * m) / (1 + m * m)


def sinm(m):
    return 2 * m / (1 + m * m)


def width(m):
    return cosm(m) + sinm(m)


def fat(w):
    return w - gam * (w * w - 1)


class TiltBox:
    def __init__(self, m0, m1, sg):
        m0, m1 = Fr(m0), Fr(m1)
        if not (MMIN <= m0 <= m1 <= MMAX) or sg not in (1, -1):
            raise ValueError("bad tilt box")
        self.m0, self.m1, self.sg = m0, m1, sg
        # w = cos t + sin t: w'(m) has the sign of 1 - 2m - m^2, so w is unimodal with max at sqrt2 - 1
        self.wlo = min(width(m0), width(m1))
        if m1 * m1 + 2 * m1 <= 1:
            self.whi = width(m1)
        elif m0 * m0 + 2 * m0 >= 1:
            self.whi = width(m0)
        else:
            self.whi = S2HI
        # fat(w) is decreasing for w >= 1/(2 gam), and w >= 1
        self.flo = fat(self.whi)
        self.W = self.s2_lower()

    def s2_lower(self):
        """lower bound of phi(Delta) = |cos D| + |sin D| over D = sg t - psi, t in [t0,t1], |psi| <= eps.
        Own derivation: if t0 > eps then |D| in [t0-eps, t1+eps] subset (0, pi/2), phi = sqrt2 sin(|D|+pi/4) is
        concave there, min at an end.  cos eps >= 1 - eps^2/2 > 0, 0 <= sin eps <= eps.
        phi(t0-eps) = (c0+a0) cos eps + (a0-c0) sin eps;  phi(t1+eps) = (c1+a1) cos eps + (c1-a1) sin eps.
        t0 > eps is certified by sin t0 > eps.  Otherwise the trivial bound 1."""
        c0, a0 = cosm(self.m0), sinm(self.m0)
        if not a0 > eps:
            return Fr(1)
        c1, a1 = cosm(self.m1), sinm(self.m1)
        ce = 1 - eps * eps / 2

        def lowb(p, q):         # lower bound of p cos e + q sin e for p > 0
            return p * ce + (q * eps if q < 0 else 0)
        return max(Fr(1), min(lowb(c0 + a0, a0 - c0), lowb(c1 + a1, c1 - a1)))


def frame_T(tb):
    mc = (tb.m0 + tb.m1) / 2
    cc, ac = cosm(mc), sinm(mc)
    c0, a0, c1, a1 = cosm(tb.m0), sinm(tb.m0), cosm(tb.m1), sinm(tb.m1)
    # sin and cos of t1 - tc and tc - t0 (both in [0, pi/2))
    sp, sq = a1 * cc - c1 * ac, ac * c0 - cc * a0
    kp, kq = c1 * cc + a1 * ac, cc * c0 + ac * a0
    assert sp >= 0 and sq >= 0 and kp > 0 and kq > 0
    return (cc, tb.sg * ac, max(sp, sq), 1 - min(kp, kq))


FR_A = (Fr(1), Fr(0), Fr(1, 64), Fr(1, 8192))   # |psi| <= 1/64: sin|psi| <= 1/64, 1 - cos psi <= psi^2/2 <= 1/8192
FR_0 = (Fr(1), Fr(0), Fr(0), Fr(0))


# ------------------------------------------------------------------ sector tables (rational unit vectors)
def unitv(t):
    t = Fr(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


ST = [Fr(0), Fr(1317, 10000), Fr(268, 1000), Fr(4142, 10000), Fr(5774, 10000), Fr(7673, 10000), Fr(1)]
SB = [Fr(655, 10000), Fr(1989, 10000), Fr(3395, 10000), Fr(4931, 10000), Fr(6682, 10000), Fr(877, 1000)]
SECT = []
for _j in range(6):
    assert ST[_j] <= SB[_j] <= ST[_j + 1]
    _e0, _e1, _b = unitv(ST[_j]), unitv(ST[_j + 1]), unitv(SB[_j])
    _k = min(_e0[0] * _b[0] + _e0[1] * _b[1], _e1[0] * _b[0] + _e1[1] * _b[1])
    assert _k > 0
    SECT.append((_e0, _e1, _b, _k))


def r90(v, q):
    x, y = v
    for _ in range(q):
        x, y = -y, x
    return (x, y)


# ------------------------------------------------------------------ disjunctions (own enumeration)
def R(n0, fr, c0, pt, ce, name):
    return ("R", (Fr(n0[0]), Fr(n0[1])), fr, Fr(c0), pt, ce, name)


def clear_opts(pt, rho, fr, ce, tag):
    """dist(pt, Q) >= rho, Q the closed unit square with centre ce and frame fr (alpha = u.(pt-ce), beta = v.(pt-ce)).
    E(g,u): g alpha >= 1/2+rho, -1/2 <= beta <= 1/2;  E(g,v) likewise;  V(sa,sb,j): sa alpha >= 1/2, sb beta >= 1/2,
    w = (sa alpha - 1/2, sb beta - 1/2) in the closed cone [e_j, e_j+1], b_j.w >= rho kappa_j."""
    h = Fr(1, 2)
    out = []
    for lab, a, b in (("u", (1, 0), (0, 1)), ("v", (0, 1), (1, 0))):
        for g in (1, -1):
            t = "%s:E%s%d" % (tag, lab, g)
            out.append([R((g * a[0], g * a[1]), fr, h + rho, pt, ce, t + ":0"),
                        R((-b[0], -b[1]), fr, -h, pt, ce, t + ":1"),
                        R(b, fr, -h, pt, ce, t + ":2")])
    for sa in (1, -1):
        for sb in (1, -1):
            for j, (e0, e1, b, k) in enumerate(SECT):
                t = "%s:V%d%d_%d" % (tag, sa, sb, j)
                out.append([R((sa, 0), fr, h, pt, ce, t + ":0"),
                            R((0, sb), fr, h, pt, ce, t + ":1"),
                            # det(e0, w) >= 0
                            R((-e0[1] * sa, e0[0] * sb), fr, (e0[0] - e0[1]) * h, pt, ce, t + ":2"),
                            # det(w, e1) >= 0
                            R((e1[1] * sa, -e1[0] * sb), fr, (e1[1] - e1[0]) * h, pt, ce, t + ":3"),
                            R((b[0] * sa, b[1] * sb), fr, (b[0] + b[1]) * h + rho * k, pt, ce, t + ":4")])
    return out


def circle_opts(pt, ce, r, tag):
    """|pt - ce| >= r: 24 closed cones; in the cone [e0,e1] (angle 15 deg) b.(pt-ce) >= r kappa."""
    out = []
    for q in range(4):
        for j, (e0, e1, b, k) in enumerate(SECT):
            E0, E1, B = r90(e0, q), r90(e1, q), r90(b, q)
            t = "%s:C%d_%d" % (tag, q, j)
            out.append([R((-E0[1], E0[0]), FR_0, 0, pt, ce, t + ":0"),
                        R((E1[1], -E1[0]), FR_0, 0, pt, ce, t + ":1"),
                        R(B, FR_0, r * k, pt, ce, t + ":2")])
    return out


def sat_opts(z1, f1, z2, f2, K, tag):
    """closed squares with disjoint interiors: some edge normal n of either square and g = +-1 with
    g n.(z2 - z1) >= K, where K <= 1/2 + support half-width of the other square along n."""
    out = []
    for lab, fr, e in (("a1", f1, (1, 0)), ("b1", f1, (0, 1)), ("a2", f2, (1, 0)), ("b2", f2, (0, 1))):
        for g in (1, -1):
            out.append([R((g * e[0], g * e[1]), fr, K, z2, z1, "%s:%s%d" % (tag, lab, g))])
    return out


def build_job(P, rho, cells, ts, tilts, mode):
    """Own construction of (box, base rows, disjunctions) for one job header."""
    P = (Fr(P[0]), Fr(P[1])); rho = Fr(rho)
    cset = set(cells)
    box = {}
    for c in cells:
        box["X" + nm(c)] = CBOX["X" + nm(c)]; box["Y" + nm(c)] = CBOX["Y" + nm(c)]
    base = []
    for ax, a, b, g in CHAINS:
        if a in cset and b in cset:
            va = ("X" if ax == "x" else "Y") + nm(a); vb = ("X" if ax == "x" else "Y") + nm(b)
            base.append(("L", {va: Fr(1), vb: Fr(-1)}, -g, "ch:%s:%s:%s" % (ax, nm(a), nm(b))))
    for i in ts:
        if tilts is None:
            wlo, flo = Fr(1), fat(S2HI)          # every tilt: w >= 1, f >= f(sqrt2) >= f(S2HI)
        else:
            wlo, flo = tilts[i].wlo, tilts[i].flo
        if i == 1:     # cell 0101: x - f/2 >= EL, x + f/2 <= 2s + d; B1: w/2 <= x <= V - w/2
            lo, hi = max(wlo / 2, EL + flo / 2), min(V - wlo / 2, 2 * s + d - flo / 2)
        else:          # cell 0202: x - f/2 >= 2s, x + f/2 <= ER
            lo, hi = max(wlo / 2, 2 * s + flo / 2), min(V - wlo / 2, ER - flo / 2)
        box["x%d" % i] = (lo, hi); box["y%d" % i] = (lo, hi)
    dis = {}
    for c in cells:
        dis["dk:A:" + nm(c)] = clear_opts(P, rho, FR_A, ("X" + nm(c), "Y" + nm(c)), "dk:A:" + nm(c))
    z = {1: ("x1", "y1"), 2: ("x2", "y2")}
    frs = {}
    for i in ts:
        if tilts is None:
            dis["dk:Z:%d" % i] = circle_opts(P, z[i], Fr(1, 2) + rho, "dk:Z:%d" % i)
            for c in cells:
                t = "tz:%d:%s" % (i, nm(c))
                dis[t] = clear_opts(z[i], Fr(1, 2), FR_A, ("X" + nm(c), "Y" + nm(c)), t)
        else:
            frs[i] = frame_T(tilts[i])
            dis["dk:T:%d" % i] = clear_opts(P, rho, frs[i], z[i], "dk:T:%d" % i)
            K = (1 + tilts[i].W) / 2
            for c in cells:
                t = "tc:%d:%s" % (i, nm(c))
                dis[t] = sat_opts(z[i], frs[i], ("X" + nm(c), "Y" + nm(c)), FR_A, K, t)
    if len(ts) == 2:
        if tilts is None:
            dis["zz"] = circle_opts(z[2], z[1], Fr(1), "zz")
        else:
            raise ValueError("pair-tilt jobs are not supported by this audit verifier (none occur)")
    if "aa" in mode:
        for a in cells:
            for b in cells:
                if abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1 and a < b:
                    t = "aa:%s:%s" % (nm(a), nm(b))
                    dis[t] = sat_opts(("X" + nm(a), "Y" + nm(a)), FR_A, ("X" + nm(b), "Y" + nm(b)), FR_A, Fr(1), t)
    return box, base, dis


# ------------------------------------------------------------------ realisation of a rotated row on a box
def affine(n, pt, ce):
    """n.(pt - ce) as (list of (var, coef), constant)."""
    co = {}; k = Fr(0)
    for i in (0, 1):
        if isinstance(pt[i], str):
            co[pt[i]] = co.get(pt[i], 0) + n[i]
        else:
            k += n[i] * pt[i]
        co[ce[i]] = co.get(ce[i], 0) - n[i]
    return co, k


def prep(spec):
    """precompute the affine forms X = n1.D and Y = n1p.D of a rotated spec (box independent)."""
    _, n0, fr, c0, pt, ce, name = spec
    cc, sc, smax, omc = fr
    n1 = (cc * n0[0] - sc * n0[1], sc * n0[0] + cc * n0[1])
    n1p = (-n1[1], n1[0])
    cX, kX = affine(n1, pt, ce)
    cY, kY = affine(n1p, pt, ce)
    vs = sorted(set(cX) | set(cY))
    return (tuple((v, cX.get(v, Fr(0)), cY.get(v, Fr(0))) for v in vs), kX, kY, smax, omc, c0, name)


def ranges(pre, box):
    terms, kX, kY = pre[0], pre[1], pre[2]
    Xl = Xh = kX; Yl = Yh = kY
    for v, a, b in terms:
        lo, hi = box[v]
        if a > 0:
            Xl += a * lo; Xh += a * hi
        elif a < 0:
            Xl += a * hi; Xh += a * lo
        if b > 0:
            Yl += b * lo; Yh += b * hi
        elif b < 0:
            Yl += b * hi; Yh += b * lo
    return Xl, Xh, Yl, Yh


def realise(pre, box, rng=None):
    """Own derivation (REPORT s.2, Lemma ROT): (R_phi n1).D = cos(phi) X + sin(phi) Y with X = n1.D, Y = n1p.D.
    On the box: cos(phi) X <= X + omc*max(0,-Xl) (cos phi in [1-omc, 1]); sin(phi) Y <= smax |Y| <= smax L(Y),
    L = the chord of |.| over [Yl, Yh] (|.| is convex).  So the spec implies
        X + smax L(Y) >= c0 - omc max(0, -Xl),   written   sum a_v v <= rhs.
    Returns ({var: a_v}, rhs)."""
    terms, kX, kY, smax, omc, c0, name = pre
    Xl, Xh, Yl, Yh = rng if rng is not None else ranges(pre, box)
    if Yl >= 0:
        sl, ic = Fr(1), Fr(0)
    elif Yh <= 0:
        sl, ic = Fr(-1), Fr(0)
    else:
        sl = (Yh + Yl) / (Yh - Yl)
        ic = Yh - sl * Yh           # L(Y) = sl Y + ic passes through (Yl,-Yl) and (Yh,Yh)
    ss = smax * sl
    co = {}
    for v, a, b in terms:
        c = -a - ss * b
        if c != 0:
            co[v] = c
    rhs = -c0 + omc * max(Fr(0), -Xl) + smax * ic + kX + ss * kY
    return co, rhs


def lin_min(co, box):
    t = Fr(0)
    for v, c in co.items():
        lo, hi = box[v]
        t += c * lo if c > 0 else c * hi
    return t


def dead_row(pre, box):
    """True iff the spec is infeasible on the whole box (for every orientation in the frame).
    Quick sufficient test first (own): cos(phi)X + sin(phi)Y <= Xh + omc max(0,-Xl) + smax max(|Yl|,|Yh|);
    otherwise the chord row of realise() (Lemma ROT) must have min over the box > rhs."""
    terms, kX, kY, smax, omc, c0, name = pre
    rng = ranges(pre, box)
    Xl, Xh, Yl, Yh = rng
    ub = Xh + omc * max(Fr(0), -Xl) + smax * max(abs(Yl), abs(Yh))
    if ub < c0:
        return True
    co, rhs = realise(pre, box, rng)
    return lin_min(co, box) > rhs
