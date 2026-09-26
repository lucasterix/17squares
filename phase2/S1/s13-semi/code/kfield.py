"""K = Q[t]/(P_t) exact arithmetic (python-flint fmpq_poly) + certified signs at t0 (arb balls
on rational isolating intervals) + exact E1 (Bidwell) configuration.

Own transcription of SOLUTION_20260922_2045.tex, eqs. (eq:Pt), (eq:W), (eq:Lcs), (eq:coords),
(eq:x7), (eq:y7) and Table tab:squares.  Conventions (tex, Preliminaries):
  u_i = (cos th_i, sin th_i), v_i = (-sin th_i, cos th_i),
  P_{i,k} = a_i + (e1 u_i + e2 v_i)/2, (e1,e2) = (+,+),(-,+),(-,-),(+,-) for k = 0,1,2,3,
  edge normal n_{i,m} = direction th_i + m*pi/2:  m=0: u, 1: v, 2: -u, 3: -v.
"""
from flint import fmpq_poly, fmpq, fmpz, arb, ctx, fmpz_poly
import mpmath as mp

# ---------------- integer polynomials ----------------
PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PT_ASC = list(reversed(PT_DESC))
PL_DESC = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062, -18310153596,
           32970034584, -18522084588, -93528282146, 350268230564, -662986732745, 808819596154,
           -660388959899, 358189195800, -126167814419, 26662976550, -2631254953]
W_NUM_DESC = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594,
              14421191, -89151527, 138987791, 209111141, 188406773, -23764236, -94078031,
              -52665380, -8098075, 14926500, 3689786]
W_DEN = 4958176
DEG = 18
P = fmpq_poly(PT_ASC)
assert P.degree() == DEG


class K:
    """element of K = Q[t]/(P_t), canonical representative of degree < 18"""
    __slots__ = ("p",)

    def __init__(self, p):
        if not isinstance(p, fmpq_poly):
            p = fmpq_poly([fmpq(p)]) if not isinstance(p, list) else fmpq_poly(p)
        self.p = p % P if p.degree() >= DEG else p

    def __add__(self, o): return K(self.p + (o.p if isinstance(o, K) else fmpq_poly([fmpq(o)])))
    __radd__ = __add__
    def __sub__(self, o): return K(self.p - (o.p if isinstance(o, K) else fmpq_poly([fmpq(o)])))
    def __rsub__(self, o): return K(fmpq_poly([fmpq(o)]) - self.p)
    def __neg__(self): return K(-self.p)

    def __mul__(self, o):
        if isinstance(o, K):
            return K((self.p * o.p) % P)
        return K(self.p * fmpq(o))
    __rmul__ = __mul__

    def inv(self):
        g, s, _ = self.p.xgcd(P)
        assert g.degree() == 0, "not invertible"
        return K((s / g[0]) % P)

    def __truediv__(self, o):
        if isinstance(o, K):
            return self * o.inv()
        return K(self.p / fmpq(o))

    def is_zero(self): return self.p.degree() < 0
    def __eq__(self, o): return (self - o).is_zero()
    def __hash__(self): return hash(str(self.p))
    def is_rational(self): return self.p.degree() <= 0
    def coeffs(self):
        """ascending list of DEG fmpq coefficients"""
        c = [fmpq(x) for x in self.p.coeffs()]
        return c + [fmpq(0)] * (DEG - len(c))
    def to_json(self):
        c = self.coeffs()
        while c and c[-1] == 0:
            c.pop()
        return [str(x) for x in c]
    @staticmethod
    def from_json(lst):
        return K(fmpq_poly([fmpq(*[int(z) for z in s.split('/')]) if '/' in s else fmpq(int(s)) for s in lst]) if lst else fmpq_poly([]))
    def height_bits(self):
        num = self.p.numer(); den = self.p.denom()
        mx = max([abs(int(c)) for c in num.coeffs()] + [1])
        return max(mx.bit_length(), int(den).bit_length())
    def __repr__(self): return "K(%s)" % self.p


ZERO = K(0); ONE = K(1); T = K(fmpq_poly([0, 1]))


def kpoly(desc, x):
    r = ZERO
    for c in desc:
        r = r * x + c
    return r


# ---------------- isolating intervals for t0 (exact rational endpoints) ----------------
def _pt_exact(q):
    """exact P_t(q) for rational q (fmpq)"""
    r = fmpq(0)
    for c in PT_DESC:
        r = r * q + c
    return r


def isolate_t0(bits):
    """rational [a,b] of width 2^-bits with P_t(a) < 0 < P_t(b) (sign change), inside [3/8,1/2]."""
    mp.mp.prec = bits + 64
    t = mp.findroot(lambda x: mp.polyval(PT_DESC, x), mp.mpf('0.4683814595235319420370513482829751360657'))
    for _ in range(3):
        t = t - mp.polyval(PT_DESC, t) / mp.polyval([c * (DEG - i) for i, c in enumerate(PT_DESC[:-1])], t)
    scale = fmpz(2) ** bits
    m = fmpz(int(mp.floor(t * mp.mpf(2) ** bits)))
    a = fmpq(m, scale); b = fmpq(m + 1, scale)
    # widen if necessary until exact sign change is verified
    k = 1
    while not (_pt_exact(a) < 0 < _pt_exact(b) or _pt_exact(a) > 0 > _pt_exact(b)):
        a = fmpq(m - k, scale); b = fmpq(m + 1 + k, scale); k *= 2
    assert fmpq(3, 8) < a < b < fmpq(1, 2)
    return a, b


_INTERVALS = {}


def t0_interval(bits):
    if bits not in _INTERVALS:
        _INTERVALS[bits] = isolate_t0(bits)
    return _INTERVALS[bits]


def t_ball(bits):
    a, b = t0_interval(bits)
    return arb((a + b) / 2, (b - a) / 2)


def enclose(x, bits=None):
    """arb ball containing the real image of x in K (t -> t0); adaptive precision."""
    if isinstance(x, K):
        coeffs = x.coeffs()
    else:
        coeffs = [fmpq(c) for c in x]
    hb = max([1] + [max(int(abs(c.p)).bit_length(), int(c.q).bit_length()) for c in coeffs])
    if bits is None:
        bits = hb + 256
    lvl = 256
    while lvl < bits:
        lvl *= 2
    old = ctx.prec
    ctx.prec = lvl + 64
    try:
        tb = t_ball(lvl)
        r = arb(0)
        for c in reversed(coeffs):
            r = r * tb + arb(c)
    finally:
        ctx.prec = old
    return r


def sign(x, bits=None):
    """certified sign of x(t0); 0 iff x == 0 exactly in K (K is a field, P_t irreducible)."""
    if isinstance(x, K) and x.is_zero():
        return 0
    b = bits
    for _ in range(6):
        e = enclose(x, b)
        if e > 0:
            return 1
        if e < 0:
            return -1
        b = (b or 512) * 4
    raise RuntimeError("sign undecided")


def lower(x):
    """certified rational lower bound of x(t0) (as float string / fmpq via arb lower)"""
    return enclose(x).lower()


def fl(x):
    return float(enclose(x).mid())


# ---------------- the exact E1 configuration ----------------
Wk = kpoly(W_NUM_DESC, T) / W_DEN
Tq = T * T + 1                 # T = t^2 + 1 in the tex
D = T * T - 2 * T - 1          # D = t^2 - 2t - 1
L = (T + 1) * (T + 5) / (1 + 2 * T - T * T)
c = (1 - T * T) / Tq
s = (2 * T) / Tq
W2 = Wk * Wk + 1
c7 = (1 - Wk * Wk) / W2
s7 = (2 * Wk) / W2
half = K(fmpq(1, 2)); h3 = K(fmpq(3, 2))


def P_(desc):
    return kpoly(desc, T)


x3 = P_([1, -12, -9, 0, -13, -4, -3]) / (2 * Tq * Tq * D)
y3 = -P_([1, 12, -9, 16, 11, 4, 5]) / (2 * Tq * Tq * D)
x8 = -P_([1, 4, 7, 24, 11, 4, 5]) / (2 * Tq * Tq * D)
y8 = P_([1, -8, -13, -16, -5, -8, -7]) / (2 * Tq * Tq * D)
x0 = -P_([3, 0, -8, 56, 30, 32, 16, 8, 7]) / (2 * Tq * Tq * Tq * D)
y0 = P_([1, 4, -36, -36, -18, -20, -20, -12, -7]) / (2 * Tq * Tq * Tq * D)
x5 = -P_([1, 16, 10, 8, 9]) / (2 * Tq * D)
y5 = P_([3, 2, 5]) / (2 * Tq)
x13 = P_([151, -1052, -2151, 0, -2651, -948, -349]) / (250 * Tq * Tq * D)
y13 = P_([125, -2052, 979, -2000, -1521, 52, -375]) / (250 * Tq * Tq * D)
x4 = -P_([21, 8, 379, 600, 479, 192, 121]) / (50 * Tq * Tq * D)
y4 = P_([75, -308, -359, -400, -159, -92, -125]) / (50 * Tq * Tq * D)
y15 = -P_([1, 14, 6, -6, -7]) / (2 * (T - 1) * (T + 1) * D)
x10 = P_([2, 7, 2, 3]) / (2 * Tq)


def _tw(terms):
    """sum co * t^i * w^j"""
    r = ZERO
    for (i, j, co) in terms:
        m = ONE
        for _ in range(i):
            m = m * T
        for _ in range(j):
            m = m * Wk
        r = r + m * co
    return r


x7 = _tw([(2, 4, 1), (2, 3, -6), (2, 2, 4), (2, 1, 10), (2, 0, 3), (0, 4, -1), (0, 3, -2), (0, 2, -4),
          (0, 1, -2), (0, 0, -3)]) / (2 * (T - 1) * (T + 1) * W2 * W2)
y7 = -_tw([(4, 4, 3), (4, 3, -2), (4, 2, -8), (4, 1, -2), (4, 0, 5), (3, 4, 10), (3, 3, 4), (3, 2, 48),
           (3, 1, 4), (3, 0, 6), (2, 4, 6), (2, 3, 4), (2, 2, 24), (2, 1, 4), (2, 0, 2), (1, 4, -10),
           (1, 3, -4), (1, 2, -16), (1, 1, -4), (1, 0, -6), (0, 4, -9), (0, 3, -2), (0, 2, -16),
           (0, 1, -2), (0, 0, -7)]) / (2 * (T - 1) * (T + 1) * W2 * W2 * D)

Z_, O_ = ZERO, ONE
# (x, y, cos, sin) per square, Table tab:squares
SQ = [(x0, y0, c, s), (half, L - half, O_, Z_), (half, half, O_, Z_), (x3, y3, c, s), (x4, y4, c, s),
      (x5, y5, c, s), (half, h3, O_, Z_), (x7, y7, c7, s7), (x8, y8, c, s), (h3, half, O_, Z_),
      (x10, L - half, O_, Z_), (L - half, half, O_, Z_), (L - h3, half, O_, Z_), (x13, y13, c, s),
      (L - half, L - half, O_, Z_), (half, y15, O_, Z_), (L - half, h3, O_, Z_)]
N = 17
EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
AXIS = [i for i in range(N) if SQ[i][3].is_zero()]
TILT_TH = [0, 3, 4, 5, 8, 13]


def u_(i): return (SQ[i][2], SQ[i][3])
def v_(i): return (-SQ[i][3], SQ[i][2])


def vert(i, k):
    x, y, C, S = SQ[i]
    e1, e2 = EK[k]
    return (x + (C * e1 - S * e2) * half, y + (S * e1 + C * e2) * half)


def nrm(i, m):
    x, y, C, S = SQ[i]
    return [(C, S), (-S, C), (-C, -S), (S, -C)][m]


def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def Jr(a): return (-a[1], a[0])   # rotation by +90 deg: d/dth of R(th) r = J R(th) r


def center(i): return (SQ[i][0], SQ[i][1])


def line_val(o, m, q, k, off=half):
    """n_{o,m} . (P_{q,k} - a_o) - off"""
    return dot(nrm(o, m), sub(vert(q, k), center(o))) - off


WALLS = ("x>=0", "y>=0", "x<=L", "y<=L")


def wall_val(i, k, w, Lside=None):
    Lside = L if Lside is None else Lside
    px, py = vert(i, k)
    return {"x>=0": px, "y>=0": py, "x<=L": Lside - px, "y<=L": Lside - py}[w]
