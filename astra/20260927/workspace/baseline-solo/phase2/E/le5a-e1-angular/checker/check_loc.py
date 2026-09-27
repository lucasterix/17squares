#!/usr/bin/env python3
"""le5a INDEPENDENT CHECKER for the fixed-dual localisation certificates (tiles around E1).

Independent of the primary (python-flint arb + S1.6's word.py/rig.py + code/loc.py):
  * own dyadic interval arithmetic on Python integers (scale 2^-P, outward rounding),
  * own pi (Machin), cos/sin (Taylor with remainder at the midpoint + second-order mean value enclosure), atan,
  * own E1 loader (exact K-elements of phase1/shared/e1_exact.json evaluated on the t0 isolating interval),
  * own construction of the rows of S1.6's model 'full' from the definitions (tex Def. 3.1 / links table),
  * own bootstrap: the checker recomputes the whole chain W^(0) (container) -> W^(1) -> ... itself from the
    certificate multipliers; recorded primary W values are only compared, never trusted.
Claim verified per tile (box of tree coordinates, degrees, rational):
  every packing of the type with tree coordinates in the box and L <= U_loc has
  |zeta_j - zeta^E1_j| <= W_j < 3/100 for the 26 core centre coordinates (or the tile is empty),
  and the tile lies in SEMI-E1's angular ball (|theta-theta0| + 2w <= 0.03 rad, |phi7-phi7^0| <= 0.03 rad, w <= 0.03 rad).
Exit code 0 iff every tile named in the claim file is verified; 1 otherwise; 2 on malformed input.
Usage: check_loc.py CERT.jsonl [--claim tiles|all] [--max N]"""
import sys, json
from fractions import Fraction as Fr

P = 112
ONE = 1 << P


def fl(x):
    return x >> P  # floor division for scaled ints (python >> floors)


def _from_frac(q):
    q = Fr(q)
    n = q.numerator * ONE
    lo = n // q.denominator
    hi = -((-n) // q.denominator)
    return lo, hi


class I:
    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi):
        if lo > hi:
            raise ValueError('bad interval')
        self.lo = lo
        self.hi = hi

    @staticmethod
    def q(x):
        lo, hi = _from_frac(x)
        return I(lo, hi)

    @staticmethod
    def qq(a, b):
        lo, _ = _from_frac(a)
        _, hi = _from_frac(b)
        return I(lo, hi)

    def __add__(self, o):
        if not isinstance(o, I):
            o = I.q(o)
        return I(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, o):
        if not isinstance(o, I):
            o = I.q(o)
        return I(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, I):
            o = I.q(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return I(min(p) >> P, -((-max(p)) >> P))

    __rmul__ = __mul__

    def inv(self):
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError
        # 1/x with outward rounding: ONE*ONE // x
        a = (ONE * ONE) // self.hi if self.hi > 0 else -((-ONE * ONE) // self.hi)
        b = -((-ONE * ONE) // self.lo) if self.lo > 0 else (ONE * ONE) // self.lo
        lo, hi = min(a, b), max(a, b)
        return I(lo - 1, hi + 1)

    def __truediv__(self, o):
        if not isinstance(o, I):
            o = I.q(o)
        return self * o.inv()

    def mag(self):
        return max(abs(self.lo), abs(self.hi))

    def absI(self):
        if self.lo >= 0:
            return I(self.lo, self.hi)
        if self.hi <= 0:
            return I(-self.hi, -self.lo)
        return I(0, max(-self.lo, self.hi))

    def upper_frac(self):
        return Fr(self.hi, ONE)

    def lower_frac(self):
        return Fr(self.lo, ONE)

    def mid(self):
        return (self.lo + self.hi) // 2

    def rad(self):
        return -((-(self.hi - self.lo)) // 2)

    def contains0(self):
        return self.lo <= 0 <= self.hi

    def union(self, o):
        return I(min(self.lo, o.lo), max(self.hi, o.hi))


def sym(r):
    return I(-r, r)


# ---------------------------------------------------------------- constants
def atan_series(x, terms=400):
    """atan of a rational |x| <= 1/2: alternating series, returns interval (Fractions -> I)."""
    x = Fr(x)
    s = Fr(0)
    xp = x
    x2 = x * x
    for n in range(terms):
        t = xp / (2 * n + 1)
        s += t if n % 2 == 0 else -t
        xp *= x2
        if abs(xp) < Fr(1, 2 ** (P + 20)):
            break
    rem = abs(xp) / (2 * (n + 1) + 1)
    return I.qq(s - rem, s + rem)


PI = (atan_series(Fr(1, 5)) * 16) - (atan_series(Fr(1, 239)) * 4)
DEG = PI / 180


def _taylor_cs(m):
    """cos, sin at the dyadic point m (scaled int), |m| < 2: exact partial sums + alternating remainder."""
    x = Fr(m, ONE)
    c = Fr(0)
    s = Fr(0)
    term = Fr(1)  # x^k/k!
    k = 0
    while True:
        if k % 4 == 0:
            c += term
        elif k % 4 == 1:
            s += term
        elif k % 4 == 2:
            c -= term
        else:
            s -= term
        k += 1
        term = term * x / k
        if abs(term) < Fr(1, 2 ** (P + 30)) and k > 4:
            break
    rem = abs(term) * 2  # generous: remaining alternating tails (|x| < 2, terms decreasing)
    # round partial sums to dyadic denominators to keep sizes bounded
    return I.qq(c - rem, c + rem), I.qq(s - rem, s + rem)


def cos_sin(X):
    """enclosures of cos and sin over the interval X (second-order mean value form around the midpoint)."""
    m = X.mid()
    r = max(X.hi - m, m - X.lo)
    c, s = _taylor_cs(m)
    rr = I(-r, r)
    q = (r * r) >> P
    q2 = I(-(q // 2 + 1), q // 2 + 1)
    return c - s * rr + q2, s + c * rr + q2


def sin_mono_range(A):
    """[min|sin|, max|sin|] over interval A with |A| < pi/2 (checked)."""
    halfpi = PI * Fr(1, 2)
    if not (A.hi < halfpi.lo and A.lo > -halfpi.lo):
        raise ValueError('abs sin domain')
    if A.contains0():
        amax = max(-A.lo, A.hi)
        _, s = cos_sin(I(amax, amax))
        return I(0, s.hi)
    if A.lo > 0:
        _, s1 = cos_sin(I(A.lo, A.lo))
        _, s2 = cos_sin(I(A.hi, A.hi))
    else:
        _, s1 = cos_sin(I(-A.hi, -A.hi))
        _, s2 = cos_sin(I(-A.lo, -A.lo))
    return I(max(0, s1.lo), s2.hi)


# ---------------------------------------------------------------- E1 exact data
E1PATH = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'


def load_e1():
    d = json.load(open(E1PATH))
    a, b = [Fr(s) for s in d['t0_isolating_interval']]
    T = I.qq(a, b)

    def ev(coeffs):
        acc = I.q(0)
        for c in reversed(coeffs):
            acc = acc * T + Fr(c)
        return acc
    pos = {}
    for s in d['squares']:
        pos[s['i']] = (ev(s['x']), ev(s['y']))
    w0 = ev(d['K']['w'])
    Uenc = ev(d['K']['L'])
    # theta0 = 2 atan(t0), phi7^0 = 2 atan(w0) (degrees); atan on the interval by monotonicity at both ends
    def atan_I(X):
        lo = atan_series(Fr(X.lo, ONE))
        hi = atan_series(Fr(X.hi, ONE))
        return I(lo.lo, hi.hi)
    th0 = atan_I(T) * 2 / DEG
    p70 = atan_I(w0) * 2 / DEG
    # cross-check: cos(theta0) against the exact c(t0) of square 8
    c8 = ev(d['squares'][8]['cos'])
    cth, _ = cos_sin(atan_I(T) * 2)
    if not (abs(c8.mid() - cth.mid()) < (ONE >> 60)):
        raise SystemExit('E1 cross-check failed')
    return pos, th0, p70, Uenc


# ---------------------------------------------------------------- model 'full' (S1.6 Def. 3.1), own construction
PARAMS = ('th', 'r38', 'r80', 'r313', 'r48', 'r05', 'd1', 'd2', 'd6', 'd10', 'd11', 'd12', 'd14', 'd15', 'd16', 'p7')
PIX = {p: k for k, p in enumerate(PARAMS)}
SQUARES = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16)
BLOCKS = {0, 3, 4, 5, 8, 13}
FRAMES = {1, 2, 6, 10, 11, 12, 14, 15, 16}
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
H = Fr(1, 2)
# absolute angle of each square as a linear form in the tree parameters
ANG = {8: {'th': 1}, 3: {'th': 1, 'r38': -1}, 0: {'th': 1, 'r80': 1}, 4: {'th': 1, 'r48': -1},
       13: {'th': 1, 'r38': -1, 'r313': 1}, 5: {'th': 1, 'r80': 1, 'r05': 1}, 7: {'p7': 1}}
for _q in FRAMES:
    ANG[_q] = {'d%d' % _q: 1}
# links: name -> (A, B, kind, candidate normals [(sq, axis, sign)], transverse axes [(sq, axis)])
LK = [
    ('b38', 3, 8, 'bb', [(3, 0, 1), (8, 0, 1)], [(3, 1), (8, 1)]),
    ('b80', 8, 0, 'bb', [(8, 0, 1), (0, 0, 1)], [(8, 1), (0, 1)]),
    ('b313', 3, 13, 'bb', [(3, 1, -1), (13, 1, -1)], [(3, 0), (13, 0)]),
    ('b48', 4, 8, 'bb', [(4, 1, 1), (8, 1, 1)], [(4, 0), (8, 0)]),
    ('b05', 0, 5, 'bb', [(0, 1, -1), (5, 1, -1)], [(0, 0), (5, 0)]),
    ('f26', 2, 6, 'ff', [(2, 1, 1), (6, 1, 1)], [(2, 0), (6, 0)]),
    ('f1112', 11, 12, 'ff', [(11, 0, -1), (12, 0, -1)], [(11, 1), (12, 1)]),
    ('f1116', 11, 16, 'ff', [(11, 1, 1), (16, 1, 1)], [(11, 0), (16, 0)]),
    ('x36', 3, 6, 'bf', [(3, 0, -1)], [(3, 1), (6, 0), (6, 1)]),
    ('x014', 0, 14, 'bf', [(0, 0, 1)], [(0, 1), (14, 0), (14, 1)]),
    ('x315', 3, 15, 'bf', [(3, 1, 1)], [(3, 0), (15, 0), (15, 1)]),
    ('x010', 0, 10, 'bf', [(0, 1, 1)], [(0, 0), (10, 0), (10, 1)]),
    ('x1312', 13, 12, 'bf', [(13, 1, -1)], [(13, 0), (12, 0), (12, 1)]),
    ('x416', 4, 16, 'bf', [(4, 1, -1)], [(4, 0), (16, 0), (16, 1)]),
    ('x165', 16, 5, 'bf', [(16, 1, 1)], [(16, 0), (5, 0), (5, 1)]),
    ('p71', 7, 1, 'pf', [(7, 1, 1)], [(7, 0), (1, 0), (1, 1)]),
    ('p710', 7, 10, 'pf', [(7, 0, 1)], [(7, 1), (10, 0), (10, 1)]),
    ('p715', 7, 15, 'pf', [(7, 0, -1)], [(7, 1), (15, 0), (15, 1)]),
    ('p87', 8, 7, 'pb', [(8, 1, 1)], [(8, 0), (7, 0), (7, 1)]),
]
MERGED = {'b38', 'b80', 'b05', 'f26', 'f1112', 'f1116'}
BRANCHED = ('b313', 'b48')
NV = 2 * len(SQUARES) + 1
IL = NV - 1
TREE_PARAMS, TREE_ANG = PARAMS, dict(ANG)
ABS_PARAMS = tuple('a%d' % q for q in SQUARES)
ABS_ANG = {q: {'a%d' % q: 1} for q in SQUARES}


def set_mode(kind):
    global PARAMS, PIX, ANG
    if kind == 'abs':
        PARAMS, ANG = ABS_PARAMS, ABS_ANG
    else:
        PARAMS, ANG = TREE_PARAMS, TREE_ANG
    PIX = {p: k for k, p in enumerate(PARAMS)}


def vx(q, c):
    return 2 * SQUARES.index(q) + (0 if c == 'x' else 1)


def lin_add(*terms):
    out = {}
    for coef, form in terms:
        for k, v in form.items():
            out[k] = out.get(k, Fr(0)) + Fr(coef) * v
    return {k: v for k, v in out.items() if v != 0}


class AD:
    """interval value + interval gradient (dict param index -> I)."""
    __slots__ = ('v', 'g')

    def __init__(self, v, g):
        self.v = v
        self.g = g

    def __add__(self, o):
        if isinstance(o, AD):
            g = dict(self.g)
            for k, a in o.g.items():
                g[k] = g[k] + a if k in g else a
            return AD(self.v + o.v, g)
        return AD(self.v + o, dict(self.g))

    __radd__ = __add__

    def __neg__(self):
        return AD(-self.v, {k: -a for k, a in self.g.items()})

    def __sub__(self, o):
        return self + (-o)

    def scale(self, c):
        return AD(self.v * c, {k: a * c for k, a in self.g.items()})

    def __mul__(self, o):
        if isinstance(o, AD):
            g = {k: a * o.v for k, a in self.g.items()}
            for k, a in o.g.items():
                g[k] = g[k] + self.v * a if k in g else self.v * a
            return AD(self.v * o.v, g)
        return self.scale(o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        inv = o.v.inv()
        q = self.v * inv
        g = {k: a * inv for k, a in self.g.items()}
        for k, a in o.g.items():
            t = -(q * inv * a)
            g[k] = g[k] + t if k in g else t
        return AD(q, g)


class Env:
    """parameter values (point or box) -> angle forms as AD (value over the set, gradient over the set)."""

    def __init__(self, lo_deg, hi_deg, point):
        self.cache = {}
        self.pv = {}
        for p in PARAMS:
            lo, hi = Fr(lo_deg[p]), Fr(hi_deg[p])
            if point:
                c = (lo + hi) / 2
                self.pv[p] = I.q(c) * DEG
            else:
                self.pv[p] = I.qq(lo, hi) * DEG

    def form(self, f):
        v = I.q(0)
        g = {}
        for p, c in f.items():
            v = v + self.pv[p] * c
            g[PIX[p]] = I.q(c)
        return AD(v, g)

    def cs(self, f):
        key = tuple(sorted(f.items()))
        if key not in self.cache:
            a = self.form(f)
            c, s = cos_sin(a.v)
            self.cache[key] = (AD(c, {k: -(s * d) for k, d in a.g.items()}), AD(s, {k: c * d for k, d in a.g.items()}), a)
        return self.cache[key]


def axis(env, q, k, s=1):
    c, sn, _ = env.cs(ANG[q])
    a = (c, sn) if k == 0 else (-sn, c)
    return a if s == 1 else (-a[0], -a[1])


def build_rows(env, branch):
    """rows: name -> (coef dict var->AD or Fr, rs AD, vc Fr, va AD or None).  a.zeta <= rs + vc |sin va|."""
    R = {}
    for q in SQUARES:
        c, s, _ = env.cs(ANG[q])
        for coord in 'xy':
            j = vx(q, coord)
            if q in FRAMES:
                R['W%d%slo' % (q, coord)] = ({j: Fr(-1)}, c.scale(-H), Fr(-1, 2), env.form(ANG[q]))
                R['W%d%shi' % (q, coord)] = ({j: Fr(1), IL: Fr(-1)}, c.scale(-H), Fr(-1, 2), env.form(ANG[q]))
            else:
                R['W%d%slo' % (q, coord)] = ({j: Fr(-1)}, (c + s).scale(-H), Fr(0), None)
                R['W%d%shi' % (q, coord)] = ({j: Fr(1), IL: Fr(-1)}, (c + s).scale(-H), Fr(0), None)
    for (nm, A, B, kind, N, T) in LK:
        xa, ya, xb, yb = vx(A, 'x'), vx(A, 'y'), vx(B, 'x'), vx(B, 'y')

        def dot(m):   # m . (z_B - z_A) <= ...
            return {xb: m[0], yb: m[1], xa: -m[0], ya: -m[1]}

        def neg(m):   # -m . (z_B - z_A) <= ...
            return {xb: -m[0], yb: -m[1], xa: m[0], ya: m[1]}
        if kind in ('bb', 'ff'):
            rf = lin_add((1, ANG[B]), (-1, ANG[A]))
            cr, sr, ra = env.cs(rf)
            rs_rho = (cr + 1).scale(H)
            vc_rho = Fr(1, 2)
            if nm in MERGED:
                qa, ka, sa = N[0]
                mf = lin_add((H, ANG[A]), (H, ANG[B]))
                cm, sm, _ = env.cs(mf)
                ua = (cm, sm)
                n = ua if ka == 0 else (-sm, cm)
                if sa == -1:
                    n = (-n[0], -n[1])
                ch, _, _ = env.cs({k: v * H for k, v in rf.items()})
                R['M%s' % nm] = (neg(n), -(cr / ch), Fr(0), None)
            else:
                n = axis(env, *N[branch[nm]])
                R['S%s' % nm] = (neg(n), -rs_rho, Fr(-1, 2), ra)
            for (q, k) in T:
                m = axis(env, q, k)
                R['T%s_%d%d+' % (nm, q, k)] = (dot(m), rs_rho, vc_rho, ra)
                R['T%s_%d%d-' % (nm, q, k)] = (neg(m), rs_rho, vc_rho, ra)
            for (q, k, s) in N:
                m = axis(env, q, k, s)
                R['N%s_%d%d%s' % (nm, q, k, '+' if s == 1 else '-')] = (neg(m), rs_rho, vc_rho, ra)
        elif kind == 'pb':
            af = lin_add((1, ANG[8]), (-1, ANG[7]))
            ca, sa_, aa = env.cs(af)
            rs_rho = (ca + 1).scale(H)
            n = axis(env, *N[0])
            R['S%s' % nm] = (neg(n), -rs_rho, Fr(-1, 2), aa)
            for (q, k) in T:
                m = axis(env, q, k)
                R['T%s_%d%d+' % (nm, q, k)] = (dot(m), rs_rho, Fr(1, 2), aa)
                R['T%s_%d%d-' % (nm, q, k)] = (neg(m), rs_rho, Fr(1, 2), aa)
            for (q, k, s) in N:
                m = axis(env, q, k, s)
                R['N%s_%d%d%s' % (nm, q, k, '+' if s == 1 else '-')] = (neg(m), rs_rho, Fr(1, 2), aa)
        else:
            if kind == 'bf':
                blk, frm = (A, B) if A in BLOCKS else (B, A)
                af = lin_add((1, ANG[blk]), (-1, ANG[frm]))
            else:
                other = B if A == 7 else A
                af = lin_add((1, ANG[7]), (-1, ANG[other]))
            ca, sa_, _ = env.cs(af)
            rho = (ca + sa_ + 1).scale(H)
            n = axis(env, *N[0])
            R['S%s' % nm] = (neg(n), -rho, Fr(0), None)
            for (q, k) in T:
                m = axis(env, q, k)
                R['T%s_%d%d+' % (nm, q, k)] = (dot(m), rho, Fr(0), None)
                R['T%s_%d%d-' % (nm, q, k)] = (neg(m), rho, Fr(0), None)
            for (q, k, s) in N:
                m = axis(env, q, k, s)
                R['N%s_%d%d%s' % (nm, q, k, '+' if s == 1 else '-')] = (neg(m), rho, Fr(0), None)
    return R


def domain_ok(env):
    """validity of the row formulas on the box (S1.6 Prop. lp domain facts)."""
    q90 = PI * Fr(1, 2)
    q45 = PI * Fr(1, 4)
    for q in SQUARES:
        a = env.form(ANG[q]).v
        if q in FRAMES:
            if not (a.lo > (-q45).hi and a.hi < q45.lo):
                return False
        elif not (a.lo > 0 and a.hi < q90.lo):
            return False
    for (nm, A, B, kind, N, T) in LK:
        if kind in ('bb', 'ff'):
            a = env.form(lin_add((1, ANG[B]), (-1, ANG[A]))).v
            if not (a.lo > (-q45).hi and a.hi < q45.lo):
                return False
        elif kind == 'pb':
            a = env.form(lin_add((1, ANG[8]), (-1, ANG[7]))).v
            if not (a.lo > (-q90).hi and a.hi < q90.lo):
                return False
        else:
            if kind == 'bf':
                blk, frm = (A, B) if A in BLOCKS else (B, A)
                a = env.form(lin_add((1, ANG[blk]), (-1, ANG[frm]))).v
            else:
                other = B if A == 7 else A
                a = env.form(lin_add((1, ANG[7]), (-1, ANG[other]))).v
            if not (a.lo > 0 and a.hi < q90.lo):
                return False
    return True


def cval(x):
    return x.v if isinstance(x, AD) else I.q(x)


class TileData:
    def __init__(self, lo, hi, branch):
        self.ep = Env(lo, hi, True)
        self.eb = Env(lo, hi, False)
        if not domain_ok(self.eb):
            raise ValueError('domain')
        self.rp = build_rows(self.ep, branch)
        self.rb = build_rows(self.eb, branch)
        self.H = [((I.q(Fr(hi[p])) - I.q(Fr(lo[p]))) * DEG) * H for p in PARAMS]
        self.vr = {}

    def vrange(self, nm, va):
        if nm not in self.vr:
            self.vr[nm] = sin_mono_range(va.v)
        return self.vr[nm]

    def bound(self, obj, lam, W, ref, uloc):
        """upper bound (Fraction) of sigma*(zeta_j - ref_j), as in the primary's formula (independent evaluation)."""
        j0, sg = obj
        e = [I.q(0) for _ in range(NV)]
        Tc = I.q(0)
        grad = [I.q(0) for _ in PARAMS]
        TV = I.q(0)
        cross = {}
        for nm, l in lam.items():
            if l < 0:
                raise ValueError('negative multiplier')
            L_ = I.q(l)
            if nm == 'LU':
                e[IL] = e[IL] + L_
                Tc = Tc + L_ * uloc
                continue
            if nm not in self.rp:
                raise KeyError(nm)
            cop, rsp, vcp, vap = self.rp[nm]
            cob, rsb, vcb, vab = self.rb[nm]
            for j, v in cop.items():
                e[j] = e[j] + L_ * cval(v)
            Tc = Tc + L_ * rsp.v
            for k, a in rsb.g.items():
                grad[k] = grad[k] + L_ * a
            for j, v in cob.items():
                if isinstance(v, AD):
                    for k, a in v.g.items():
                        grad[k] = grad[k] - L_ * a * ref[j]
                        cross[(j, k)] = cross[(j, k)] + L_ * a if (j, k) in cross else L_ * a
            if vcb != 0:
                sr = self.vrange(nm, vab)
                TV = TV + L_ * (sr * vcb)
        e[j0] = e[j0] - sg
        tot = Tc + TV
        for k in range(len(PARAMS)):
            tot = tot + I(0, grad[k].mag()) * self.H[k]
        for (j, k), g in cross.items():
            if j == IL:
                continue
            tot = tot + I(0, g.mag()) * self.H[k] * W[j]
        for j in range(NV):
            tot = tot + I(0, e[j].mag()) * uloc
        tot = tot - I.q(ref[j0]) * sg
        return tot.upper_frac()


def check_tile(rec, e1, uloc, verbose=False, mode='loc'):
    pos, th0, p70, Uenc = e1
    lo = {k: Fr(v) for k, v in rec['lo'].items()}
    hi = {k: Fr(v) for k, v in rec['hi'].items()}
    kind = rec.get('kind', 'tree')
    set_mode(kind)
    if set(lo) != set(PARAMS) or set(hi) != set(PARAMS):
        return False, 'parameter set mismatch'
    ref = [Fr(v) for v in rec['ref']]
    rho = I.q(Fr(3, 100)) / DEG
    if kind == 'abs':
        # (1) box contains the absolute eps-box around E1's angles; (2) inside SEMI-E1's angular ball (core squares)
        eps = Fr(rec['eps'])
        for q in SQUARES:
            c = th0 if q in BLOCKS else (p70 if q == 7 else I.q(0))
            if not (I.q(lo['a%d' % q]).hi <= (c - I.q(eps)).lo and I.q(hi['a%d' % q]).lo >= (c + I.q(eps)).hi):
                return False, 'abs box does not contain the eps-box'
            if q in CORE and mode == 'loc':
                d = max((I.q(hi['a%d' % q]) - c).mag(), (I.q(lo['a%d' % q]) - c).mag())
                if not d <= rho.lo:
                    return False, 'not in SEMI ball'
    else:
        w = Fr(rec['w'])
        # (1) the box: stiff coordinates in [-w, w] exactly
        for p in PARAMS:
            if p not in ('th', 'p7') and (lo[p] != -w or hi[p] != w):
                return False, 'stiff box mismatch'
        # (2) SEMI angular ball: |theta - theta0| + 2w <= rho, |phi7 - phi7^0| <= rho, w <= rho (degrees)
        dth = max((I.q(hi['th']) - th0).mag(), (I.q(lo['th']) - th0).mag())
        dp7 = max((I.q(hi['p7']) - p70).mag(), (I.q(lo['p7']) - p70).mag())
        if mode == 'loc' and not (dth + 2 * w * ONE <= rho.lo and dp7 <= rho.lo and w * ONE <= rho.lo):
            return False, 'not in SEMI ball'
    # (3) bootstrap chain recomputed here
    sets = rec['certs']
    branches = ['00', '01', '10', '11']
    W = [Fr(0)] * NV
    for j in range(NV - 1):
        W[j] = max(ref[j] - H, uloc.upper_frac() - H - ref[j])
    alive = list(branches)
    tds = {}
    for bk in branches:
        tds[bk] = TileData(lo, hi, {'b313': int(bk[0]), 'b48': int(bk[1])})
    nrounds = len(rec['rounds']) - 1
    objs = [(vx(q, c), s) for q in SQUARES for c in 'xy' for s in (1, -1)] + [(IL, -1)]
    for r in range(1, nrounds + 1):
        cs = sets[min(r - 1, len(sets) - 1)]
        bnd = {}
        for bk in alive:
            for (j, s) in objs:
                key = '%s|%d|%d' % (bk, j, s)
                lam = cs.get(key)
                if lam is None:
                    bnd[(bk, j, s)] = None
                    continue
                lamq = {nm: Fr(int(v), 2 ** 40) for nm, v in lam.items()}
                bnd[(bk, j, s)] = tds[bk].bound((j, s), lamq, W, ref, uloc)
        newalive = []
        for bk in alive:
            bl = bnd.get((bk, IL, -1))
            if bl is not None and ref[IL] - bl > uloc.upper_frac():
                continue  # branch certified empty: every packing of the tile realising bk has L > U_loc
            newalive.append(bk)
        alive = newalive
        if not alive:
            return True, 'EMPTY (round %d)' % r
        newW = list(W)
        for j in range(NV - 1):
            vals = []
            ok = True
            for bk in alive:
                bp, bm = bnd.get((bk, j, 1)), bnd.get((bk, j, -1))
                if bp is None or bm is None:
                    ok = False
                    break
                vals.append(max(bp, bm))
            if ok:
                newW[j] = min(W[j], max(vals))
        W = newW
    if mode == 'main':
        return False, 'not empty (main mode requires L > threshold on the whole tile)'
    # (4) final: core coordinates within 3/100 of E1 (|zeta - E1| <= W + |ref - E1|)
    worst = Fr(0)
    for q in CORE:
        for ci, c in enumerate('xy'):
            j = vx(q, c)
            d = (I.q(ref[j]) - pos[q][ci]).absI().upper_frac()
            tot = W[j] + d
            worst = max(worst, tot)
    if worst < Fr(3, 100):
        return True, 'LOCALISED core <= %.6f' % float(worst)
    return False, 'core bound %.6f >= 3/100' % float(worst)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = sys.argv[1]
    mx = None
    if '--max' in sys.argv:
        mx = int(sys.argv[sys.argv.index('--max') + 1])
    e1 = load_e1()
    try:
        recs = [json.loads(l) for l in open(path) if l.strip()]
    except Exception as ex:
        print('malformed', ex)
        sys.exit(2)
    hdr = recs[0]
    if hdr.get('kind') != 'header':
        print('missing header')
        sys.exit(2)
    uloc = I.q(Fr(hdr['uloc']))
    # U_loc must exceed U (the handover bound is meaningful) -- informational check
    ok_all = True
    n_ok = n_loc = n_empty = 0
    worst = 0.0
    tiles = recs[1:] if mx is None else recs[1:1 + mx]
    for rec in tiles:
        rec.setdefault('ref', hdr['ref'])
        try:
            ok, msg = check_tile(rec, e1, uloc, mode=hdr.get('mode', 'loc'))
        except (ValueError, KeyError, ZeroDivisionError) as ex:
            ok, msg = False, 'error %s' % ex
        claimed = rec.get('claim', True)
        if claimed and not ok:
            ok_all = False
        if ok:
            n_ok += 1
            if msg.startswith('EMPTY'):
                n_empty += 1
            else:
                n_loc += 1
                worst = max(worst, float(msg.split()[-1]))
        print('tile', rec['tile'], 'claim' if claimed else 'noclaim', 'OK' if ok else 'FAIL', msg, flush=True)
    print('SUMMARY tiles %d verified %d (localised %d, empty %d) worst core %.6f -> %s'
          % (len(tiles), n_ok, n_loc, n_empty, worst, 'ALL CLAIMED VERIFIED' if ok_all else 'REJECTED'))
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
