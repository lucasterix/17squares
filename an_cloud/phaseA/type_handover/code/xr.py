"""xr.py -- exact rational interval arithmetic and rigorous rational trigonometric constants (PRIMARY path).

No floating point is used for any decision.  Intervals are pairs (lo, hi) of fractions.Fraction.
Angles of squares are carried by the half-angle tangent tau = tan(phi/2) of the REPRESENTATIVE phi (|phi| < 90 deg),
so cos(phi) = (1-tau^2)/(1+tau^2), sin(phi) = 2 tau/(1+tau^2) are rational in tau.
Degree constants (window widths, domain ends) enter only through rigorous rational bounds of tan(alpha/2),
computed from pi in [PI_LO, PI_HI] and alternating Taylor series with explicit remainder (x <= 1)."""
from fractions import Fraction as F

# pi = 3.14159265358979323846264338...; 20 correct decimals, the bracket is rigorous.
PI_LO = F(314159265358979323846, 10 ** 20)
PI_HI = F(314159265358979323847, 10 ** 20)
DEN = 10 ** 40          # outward rounding grid for constants


def rdown(q, den=DEN):
    q = F(q)
    return F((q.numerator * den) // q.denominator, den)


def rup(q, den=DEN):
    q = F(q)
    return F(-((-q.numerator * den) // q.denominator), den)


def _sin_bounds(x):
    """0 <= x <= 1 rational: (lo, hi) with lo <= sin x <= hi (alternating series, decreasing terms)."""
    x = F(x)
    assert 0 <= x <= 1
    term = x; s = x; k = 1; lo = hi = None
    while True:
        nxt = -term * x * x / ((2 * k) * (2 * k + 1))
        s2 = s + nxt
        # partial sums alternate around sin x; terms decrease in modulus for x <= 1
        lo_c, hi_c = min(s, s2), max(s, s2)
        if abs(nxt) < F(1, 10 ** 45):
            return rdown(lo_c), rup(hi_c)
        term = nxt; s = s2; k += 1


def _cos_bounds(x):
    x = F(x)
    assert 0 <= x <= 1
    term = F(1); s = F(1); k = 1
    while True:
        nxt = -term * x * x / ((2 * k - 1) * (2 * k))
        s2 = s + nxt
        lo_c, hi_c = min(s, s2), max(s, s2)
        if abs(nxt) < F(1, 10 ** 45):
            return rdown(lo_c), rup(hi_c)
        term = nxt; s = s2; k += 1


_tan_cache = {}


def tan_half_deg(alpha):
    """rigorous rational bounds (lo, hi) of tan(alpha/2), alpha a rational number of DEGREES, |alpha| <= 114."""
    alpha = F(alpha)
    if alpha in _tan_cache:
        return _tan_cache[alpha]
    if alpha < 0:
        lo, hi = tan_half_deg(-alpha)
        res = (-hi, -lo)
    elif alpha == 0:
        res = (F(0), F(0))
    else:
        # x = alpha/2 in radians, x in [xl, xh] subset (0, 1]
        xl = alpha * PI_LO / 360
        xh = alpha * PI_HI / 360
        assert xh <= 1
        sl, _ = _sin_bounds(xl)
        _, sh = _sin_bounds(xh)
        cl, _ = _cos_bounds(xh)
        _, ch = _cos_bounds(xl)
        assert cl > 0
        res = (rdown(sl / ch), rup(sh / cl))
    _tan_cache[alpha] = res
    return res


def tau_of_deg_outer(lo_deg, hi_deg):
    """rational tau-interval CONTAINING {tan(phi/2): phi in [lo_deg, hi_deg]} (outward)."""
    return tan_half_deg(lo_deg)[0], tan_half_deg(hi_deg)[1]


def tau_of_deg_inner(lo_deg, hi_deg):
    """rational tau-interval CONTAINED in {tan(phi/2): phi in [lo_deg, hi_deg]} (inward)."""
    return tan_half_deg(lo_deg)[1], tan_half_deg(hi_deg)[0]


# ------------------------------------------------------------------ interval arithmetic on Fractions
def I(a, b=None):
    a = F(a)
    b = a if b is None else F(b)
    assert a <= b, (a, b)
    return (a, b)


def iadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def isub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def ineg(a):
    return (-a[1], -a[0])


def imul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


def iscale(s, a):
    """s > 0 scalar or interval with s[0] > 0"""
    if isinstance(s, tuple):
        return imul(s, a)
    return (s * a[0], s * a[1])


def iabs(a):
    if a[0] >= 0:
        return a
    if a[1] <= 0:
        return (-a[1], -a[0])
    return (F(0), max(-a[0], a[1]))


def ihull(a, b):
    return (min(a[0], b[0]), max(a[1], b[1]))


def round_out(a, den=10 ** 24):
    """outward rounding of an interval to a coarser grid (keeps denominators small; sound)."""
    return (rdown(a[0], den), rup(a[1], den))


# ------------------------------------------------------------------ trig of a representative given by tau
def cs_of_tau(t):
    t = F(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def cos_sin_box(tau):
    """tau = (lo, hi) with -1 < lo <= hi < 1 (|phi| < 90 deg). Exact boxes of cos(phi), sin(phi)."""
    lo, hi = tau
    assert -1 < lo <= hi < 1
    c_lo_end, s_lo_end = cs_of_tau(lo)
    c_hi_end, s_hi_end = cs_of_tau(hi)
    # sin(phi) is increasing in tau on (-1,1); cos(phi) increases for tau<0, decreases for tau>0
    s = (s_lo_end, s_hi_end)
    if lo <= 0 <= hi:
        c = (min(c_lo_end, c_hi_end), F(1))
    else:
        c = (min(c_lo_end, c_hi_end), max(c_lo_end, c_hi_end))
    return c, s


def tan_diff_sup(ta, tb):
    """sup over tau_a in ta, tau_b in tb of (tau_a - tau_b)/(1 + tau_a tau_b) = tan((phi_a - phi_b)/2).
    Increasing in tau_a, decreasing in tau_b where 1 + tau_a tau_b > 0 (always for |tau|<1)."""
    x, y = ta[1], tb[0]
    return (x - y) / (1 + x * y)


def tan_diff_inf(ta, tb):
    x, y = ta[0], tb[1]
    return (x - y) / (1 + x * y)
