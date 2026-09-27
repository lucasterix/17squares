"""
g10 local tables -- rational geometry + certified 1-D underestimators (primary code path).

Conventions (fixed, one D4 normal form per configuration, no per-square folding):
  square Q(z, phi) = { z + p u + q v : |p|,|q| <= 1/2 },  u = (cos phi, sin phi), v = (-sin phi, cos phi)
  outward face normals of Q: n_k = R(k pi/2) u, k = 0..3  (u, v, -u, -v)
  omega(phi) = |cos phi| + |sin phi|   (x-width = y-width of Q)
  H(delta)   = (1 + omega(delta)) / 2  (MacIver / octagon threshold)
Reference angles phi0 are PYTHAGOREAN: t0 = tan(phi0/2) rational, so cos phi0, sin phi0 are exact rationals.
Angle boxes are phi = phi0 + e, |e| <= w, w rational (radians).
All certified statements are about these rational boxes; floats are used only to PROPOSE coefficients.
"""
from fractions import Fraction as F
import math
from flint import arb, fmpq, ctx

ctx.prec = 160


def fq(x):
    """Fraction -> fmpq"""
    x = F(x)
    return fmpq(x.numerator, x.denominator)


def iv(lo, hi):
    """arb ball enclosing the rational interval [lo, hi]."""
    lo, hi = F(lo), F(hi)
    assert lo <= hi
    mid = (lo + hi) / 2
    rad = (hi - lo) / 2
    if rad == 0:
        return arb(fq(mid))
    return arb(fq(mid), fq(rad))


def pyth(t):
    """exact (cos, sin) of phi = 2 atan(t)"""
    t = F(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def rat_t(phi, den=10 ** 12):
    """rational t approx tan(phi/2), phi first reduced to (-pi/4, pi/4] (mod pi/2)."""
    q = math.pi / 2
    p = phi - q * math.floor(phi / q + 0.5)
    if p <= -math.pi / 4:
        p += q
    if abs(p) < 1e-13:
        return F(0)
    return F(round(math.tan(p / 2) * den), den)


def normal(c, s, k):
    """n_k for a square with exact (cos, sin) = (c, s)."""
    k %= 4
    return [(c, s), (-s, c), (-c, -s), (s, -c)][k]


def rot90(n):
    return (-n[1], n[0])


# ---------------------------------------------------------------------------------------------
# certified 1-D checks:  f(e) - (a + b e) >= 0 on [elo, ehi]   (arb, bisection)
# f is given as a function arb -> arb (valid enclosure for a ball argument)
# ---------------------------------------------------------------------------------------------

def check_under(f, a, b, elo, ehi, depth=0, maxdepth=40):
    """True iff certified f(e) >= a + b e on [elo, ehi]."""
    e = iv(elo, ehi)
    g = f(e) - (arb(fq(a)) + arb(fq(b)) * e)
    if g >= 0:
        return True
    if depth >= maxdepth:
        return False
    m = (F(elo) + F(ehi)) / 2
    return (check_under(f, a, b, elo, m, depth + 1, maxdepth) and
            check_under(f, a, b, m, ehi, depth + 1, maxdepth))


def omega_fun(c0, s0):
    """e -> omega(phi0 + e) with cos phi0 = c0, sin phi0 = s0 (exact rationals)."""
    C0, S0 = arb(fq(c0)), arb(fq(s0))

    def f(e):
        ce, se = e.cos(), e.sin()
        return abs(C0 * ce - S0 * se) + abs(S0 * ce + C0 * se)
    return f


def omega_float(c0, s0, e):
    c0, s0 = float(c0), float(s0)
    ce, se = math.cos(e), math.sin(e)
    return abs(c0 * ce - s0 * se) + abs(s0 * ce + c0 * se)


def kinks(c0, s0, elo, ehi):
    """points e in (elo, ehi) where phi0 + e is a multiple of pi/2 (omega kinks: local minima)."""
    phi0 = math.atan2(float(s0), float(c0))
    q = math.pi / 2
    out = []
    kmin = math.ceil((phi0 + float(elo)) / q)
    kmax = math.floor((phi0 + float(ehi)) / q)
    for k in range(kmin, kmax + 1):
        e = k * q - phi0
        if float(elo) < e < float(ehi):
            out.append(e)
    return out


def ratf(x, den=10 ** 15):
    return F(round(x * den), den)


def kink_balls(c0, s0, elo, ehi):
    """arb enclosures of all e* = k pi/2 - phi0 that may lie in [elo, ehi] (phi0 = atan2(s0,c0))."""
    phi0 = arb.atan2(arb(fq(s0)), arb(fq(c0)))
    if phi0 is None:
        raise RuntimeError('no atan2')
    q = arb.pi() / 2
    out = []
    phif = math.atan2(float(s0), float(c0))
    for k in range(math.floor((phif + float(elo)) / (math.pi / 2)) - 1,
                   math.ceil((phif + float(ehi)) / (math.pi / 2)) + 2):
        e = k * q - phi0
        # keep if the ball may intersect [elo, ehi]
        if not (e.upper() < fq(elo) or e.lower() > fq(ehi)):
            out.append(e)
    return out


def certify_line(c0, s0, a, b, elo, ehi, scale, shift):
    """
    Certify  g(e) = shift + scale*omega(phi0+e) >= a + b e  on [elo, ehi]  (scale > 0).
    Lemma (human): on every kink-free piece, omega'' = -omega < 0, so g - (a + b e) is concave there and
    its minimum over the closed interval is attained at elo, ehi or a kink e* (where omega = 1 exactly).
    Hence it suffices to check the endpoints (arb point evaluation) and every kink (enclosure of e*).
    """
    f = omega_fun(c0, s0)
    A, B = arb(fq(a)), arb(fq(b))
    for e in (F(elo), F(ehi)):
        E = arb(fq(e))
        v = arb(fq(shift)) + arb(fq(scale)) * f(E) - (A + B * E)
        if not (v >= 0):
            return False
    for E in kink_balls(c0, s0, elo, ehi):
        v = arb(fq(shift)) + arb(fq(scale)) - (A + B * E)
        if not (v >= 0):
            return False
    return True


def omega_lines(c0, s0, elo, ehi, scale=F(1), shift=F(0), slack=F(1, 10 ** 12)):
    """
    Certified linear underestimators of  g(e) = shift + scale*omega(phi0+e)  on [elo, ehi].
    Returns list of (a, b) with g(e) >= a + b e certified on the whole interval.
    Construction: chords of the kink-free pieces (omega concave there, V-shaped minimum 1 at kinks), so the
    chords of the pieces adjacent to a kink, extended, stay below g on the whole interval.
    """
    elo, ehi = F(elo), F(ehi)
    ks = kinks(c0, s0, elo, ehi)
    pts = [float(elo)] + ks + [float(ehi)]
    lines = []
    fl = lambda e: float(shift) + float(scale) * omega_float(c0, s0, e)
    for i in range(len(pts) - 1):
        x0, x1 = pts[i], pts[i + 1]
        if x1 - x0 < 1e-15:
            continue
        b = (fl(x1) - fl(x0)) / (x1 - x0)
        a = fl(x0) - b * x0
        lines.append((ratf(a) - slack, ratf(b)))
    if not lines:  # degenerate interval
        lines.append((ratf(fl(float(elo))) - slack, F(0)))
    out = []
    for (a, b) in lines:
        for extra in (F(0), F(1, 10 ** 10), F(1, 10 ** 8), F(1, 10 ** 6)):
            if certify_line(c0, s0, a - extra, b, elo, ehi, scale, shift):
                out.append((a - extra, b))
                break
        else:
            raise RuntimeError("underestimator not certified")
    return out


def H_lines(cd, sd, elo, ehi):
    """certified underestimators of H(delta0 + e) = (1 + omega(delta0 + e))/2, cos delta0 = cd, sin = sd"""
    return omega_lines(cd, sd, elo, ehi, scale=F(1, 2), shift=F(1, 2))


def wall_lines(c0, s0, w):
    """certified underestimators of omega(phi0+e)/2 on [-w, w]"""
    return omega_lines(c0, s0, -F(w), F(w), scale=F(1, 2), shift=F(0))


def H_float(delta):
    return (1 + abs(math.cos(delta)) + abs(math.sin(delta))) / 2
