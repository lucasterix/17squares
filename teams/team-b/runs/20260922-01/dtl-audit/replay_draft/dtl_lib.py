"""Exact helpers for the Directional Transversal Lemma (family E2).
All certified quantities are rational INTERVALS (lo, hi) built from
Fractions; no floats enter any decision. Floats are for the eye only."""
from fractions import Fraction as F
from math import floor, isqrt

# ---------- rational enclosure of pi (Machin, alternating series) ----------
def _atan_inv_bounds(n, terms):
    """[lo, hi] for arctan(1/n) via alternating Taylor series (terms decrease)."""
    x = F(1, n); s = F(0); pw = x; sgn = 1
    parts = []
    for k in range(terms):
        s += sgn * pw / (2 * k + 1); parts.append(s)
        pw *= x * x; sgn = -sgn
    a, b = parts[-2], parts[-1]
    return (min(a, b), max(a, b))

def pi_bounds(terms=25):
    a = _atan_inv_bounds(5, terms); b = _atan_inv_bounds(239, terms)
    lo = 16 * a[0] - 4 * b[1]; hi = 16 * a[1] - 4 * b[0]
    return (lo, hi)

def _dn(x, D=10**40): return F(floor(F(x) * D), D)
def _up(x, D=10**40): return -_dn(-F(x), D)
_pb = pi_bounds(); PI = (_dn(_pb[0]), _up(_pb[1]))

# ---------- sqrt2 enclosure ----------
def sqrt2_bounds(digits=30):
    q = 10 ** digits
    # integer sqrt of 2*q^2
    n = 2 * q * q; r = isqrt(n)          # r^2 <= n < (r+1)^2 exactly
    return (F(r, q), F(r + 1, q))   # r^2 <= n < (r+1)^2  =>  r/q <= sqrt2 < (r+1)/q

SQ2 = sqrt2_bounds()

# ---------- sin / cos enclosures for x in [0, 1] (rational interval) ----------
def _sin_series(x, terms=20):
    s = F(0); pw = x; sgn = 1; parts = []
    for k in range(terms):
        s += sgn * pw / _fact(2 * k + 1); parts.append(s)
        pw *= x * x; sgn = -sgn
    return (min(parts[-2], parts[-1]), max(parts[-2], parts[-1]))

def _cos_series(x, terms=20):
    s = F(0); pw = F(1); sgn = 1; parts = []
    for k in range(terms):
        s += sgn * pw / _fact(2 * k); parts.append(s)
        pw *= x * x; sgn = -sgn
    return (min(parts[-2], parts[-1]), max(parts[-2], parts[-1]))

_FC = {0: 1}
def _fact(n):
    if n not in _FC: _FC[n] = n * _fact(n - 1)
    return _FC[n]

def deg_to_rad_bounds(deg):
    """deg: Fraction of degrees in [0, 57]; returns rational [lo, hi] radians."""
    d = F(deg)
    assert 0 <= d <= 57
    return (_dn(d * PI[0] / 180), _up(d * PI[1] / 180))

def sincos_bounds(deg):
    """Rigorous rational enclosures of sin, cos of an angle given in degrees,
    0 <= deg <= 57 (so x <= 1 rad: alternating series terms decrease; sin
    increasing, cos decreasing on [0,1])."""
    lo, hi = deg_to_rad_bounds(deg)
    assert hi <= 1
    s_lo = _sin_series(lo)[0]; s_hi = _sin_series(hi)[1]
    c_lo = _cos_series(hi)[0]; c_hi = _cos_series(lo)[1]
    return (s_lo, s_hi), (c_lo, c_hi)

# ---------- window length lambda(alpha, h) = cos a + sin a - h sin 2a ----------
def lambda_bounds(deg, h):
    """rational [lo, hi] of lambda(alpha,h) for alpha = deg degrees, h rational."""
    (s_lo, s_hi), (c_lo, c_hi) = sincos_bounds(deg)
    h = F(h)
    sin2_lo = 2 * s_lo * c_lo; sin2_hi = 2 * s_hi * c_hi
    return (c_lo + s_lo - h * sin2_hi, c_hi + s_hi - h * sin2_lo)

def M_lower(deg):
    """rational lower bound of M(alpha) = 1/cos(alpha)."""
    (_, _), (c_lo, c_hi) = sincos_bounds(deg)
    return 1 / c_hi

# ---------- container section profile, as an UPPER bound (rational) ----------
def section_upper(L, beta_deg, c, cmin=F(0)):
    """Upper bound of S(c) for B=[0,L]^2, direction folded angle beta (deg),
    with t = c - cmin measured from the lowest point of B. beta in {0, 45} handled
    exactly (45 via SQ2 enclosure); other beta via sincos enclosures."""
    L = F(L); t = F(c) - F(cmin)
    if beta_deg == 0:
        return L if 0 < t < L else F(0)
    if beta_deg == 45:
        E_hi = L * SQ2[1]; E_lo = L * SQ2[0]
        if t <= 0 or t >= E_hi: return F(0)
        return 2 * min(t, E_hi - t)          # S = 2 min(t, E - t); E <= E_hi
    (s_lo, s_hi), (c_lo, c_hi) = sincos_bounds(beta_deg)
    E_hi = L * (s_hi + c_hi)
    if t <= 0 or t >= E_hi: return F(0)
    plateau = L / c_lo
    rise = min(t, E_hi - t) / (s_lo * c_lo)
    return min(rise, plateau)

def count_upper(L, beta_deg, h, rho, c0, cmin=F(0), kmax=200):
    """Upper bound of N = sum_k floor(S(c0+k rho)/h), using section_upper."""
    L = F(L); h = F(h); rho = F(rho); c0 = F(c0)
    tot = 0; rows = []
    for k in range(-kmax, kmax + 1):
        S = section_upper(L, beta_deg, c0 + k * rho, cmin)
        if S > 0:
            m = floor(S / h); tot += m; rows.append((k, S, m))
    return tot, rows

if __name__ == "__main__":
    print("pi in", float(PI[0]), float(PI[1]), "width", float(PI[1]-PI[0]))
    print("sqrt2 in", float(SQ2[0]), float(SQ2[1]))
    for d in (F(3980, 100), F(3662, 100), F(45), F(199, 10)):
        (sl, sh), (cl, ch) = sincos_bounds(d)
        print("deg", float(d), "sin", float(sl), float(sh), "cos", float(cl), float(ch),
              "lambda(.,1)", [float(x) for x in lambda_bounds(d, 1)])
