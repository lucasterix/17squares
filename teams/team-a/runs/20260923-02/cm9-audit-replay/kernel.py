"""Independent exact kernel for the CM9 audit (worker cm9-audit-replay).

Written from PROBLEM.tex and the statement of NINE_DEGREE_THEOREM.tex only.
No producer code (certify.py / replay.py) is imported or executed.
Standard library only; all certificate arithmetic is fractions.Fraction.
"""
from fractions import Fraction as F

# ---------------------------------------------------------------------------
# Theorem parameters recomputed from their DEFINITIONS (V, W, epsilon only).
# ---------------------------------------------------------------------------

def constants(V=F(11689, 2500), W=F(2289, 2000), eps=F(1, 10**6)):
    b = 1 / W
    E = (W - 1) ** 2 / 2
    q = 1 - E - eps
    G = V - 2 - 2 * b
    w0 = 1 / G
    D_wall = V - 1 - F(5, 2) * b - q
    D_mid = G / 2
    D = max(D_wall, D_mid)
    T = W * W - 1
    B = (6 * W - 2 * V + 4 * q) / T
    return dict(V=V, W=W, eps=eps, b=b, E=E, q=q, G=G, w0=w0, D=D,
                D_wall=D_wall, D_mid=D_mid, T=T, B=B)


def hypotheses(k):
    """Every strict/non-strict comparison the proof uses, as booleans."""
    V, W, b, E, q, G, w0, D, T, B, eps = (k[x] for x in
        ('V', 'W', 'b', 'E', 'q', 'G', 'w0', 'D', 'T', 'B', 'eps'))
    return {
        'eps_positive': eps > 0,
        'W_gt_1': W > 1,
        'W_sq_lt_2': W * W < 2,
        'b_lt_G': b < G,
        'G_lt_1': G < 1,
        'w0_gt_1': w0 > 1,
        'w0_lt_W': w0 < W,
        'q_positive': q > 0,
        'q_lt_1_minus_E': q < 1 - E,
        'q_lt_1': q < 1,
        'q_lt_1_plus_b': q < 1 + b,           # probe order q0 < q1
        'twoD_lt_W': 2 * D < W,
        'spacing_outer': 2 * q > V - 1 - 2 * b,
        'spacing_middle': q > (V - 2 - b) / 2,
        'comparison': w0 * W + 1 > 2 * D * (w0 + W),
        'surplus': B > 4 * V - 14,
        'pin_offset_upper_is_D': V - 1 - F(5, 2) * b - q <= D,
        'G_half_le_D': G / 2 <= D,
        'slack_positive': V - 2 - 3 * b >= 0,  # chains can exist at all
    }


def margins(k):
    V, W, b, q, D, w0, T, B = (k[x] for x in ('V', 'W', 'b', 'q', 'D', 'w0', 'T', 'B'))
    return {
        'outer_spacing': 2 * q - (V - 1 - 2 * b),
        'middle_spacing': q - (V - 2 - b) / 2,
        'W_minus_2D': W - 2 * D,
        'comparison': w0 * W + 1 - 2 * D * (w0 + W),
        'surplus': B - (4 * V - 14),
    }

# ---------------------------------------------------------------------------
# Exact arithmetic in Q(sqrt5):  a + b*sqrt5
# ---------------------------------------------------------------------------

class Q5:
    __slots__ = ('a', 'b')

    def __init__(self, a, b=0):
        self.a = F(a); self.b = F(b)

    def __add__(s, o):
        o = o if isinstance(o, Q5) else Q5(o); return Q5(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __neg__(s):
        return Q5(-s.a, -s.b)

    def __sub__(s, o):
        return s + (-(o if isinstance(o, Q5) else Q5(o)))

    def __rsub__(s, o):
        return Q5(o) - s

    def __mul__(s, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def __eq__(s, o):
        o = o if isinstance(o, Q5) else Q5(o); return s.a == o.a and s.b == o.b

    def sign(s):
        """Exact sign of a + b sqrt5 by squaring with explicit case split."""
        a, b = s.a, s.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        # opposite signs: compare a^2 with 5 b^2
        if a > 0:   # b < 0: sign of a - |b| sqrt5
            d = a * a - 5 * b * b
        else:       # a < 0 < b: sign of b sqrt5 - |a|
            d = 5 * b * b - a * a
        return (d > 0) - (d < 0)

# ---------------------------------------------------------------------------
# Enclosures of pi, sin, cos with proved directions (alternating series).
# ---------------------------------------------------------------------------

def atan_bounds(x, n=40):
    """0 < x < 1: partial sums of the alternating series with strictly
    decreasing terms bracket arctan x: S_n and S_{n+1} lie on opposite sides."""
    assert 0 < x < 1
    s = F(0); terms = []
    for k in range(n + 1):
        terms.append(F((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1))
    s_n = sum(terms[:n]); s_n1 = s_n + terms[n]
    return min(s_n, s_n1), max(s_n, s_n1)


def pi_bounds(n=40):
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a_lo, a_hi = atan_bounds(F(1, 5), n)
    c_lo, c_hi = atan_bounds(F(1, 239), n)
    return 16 * a_lo - 4 * c_hi, 16 * a_hi - 4 * c_lo


def _alt_bracket(terms):
    s_n = sum(terms[:-1]); s_n1 = s_n + terms[-1]
    return min(s_n, s_n1), max(s_n, s_n1)


def sin_bounds_point(t, n=20):
    """0 <= t <= 1: terms t^(2k+1)/(2k+1)! strictly decrease, so the
    alternating partial sums bracket sin t."""
    assert 0 <= t <= 1
    terms = []; fact = 1
    for k in range(n + 1):
        if k > 0:
            fact *= (2 * k) * (2 * k + 1)
        terms.append(F((-1) ** k) * t ** (2 * k + 1) / fact)
    return _alt_bracket(terms)


def cos_bounds_point(t, n=20):
    assert 0 <= t <= 1
    terms = []; fact = 1
    for k in range(n + 1):
        if k > 0:
            fact *= (2 * k - 1) * (2 * k)
        terms.append(F((-1) ** k) * t ** (2 * k) / fact)
    return _alt_bracket(terms)


def width_bounds_interval(t_lo, t_hi):
    """t in [t_lo, t_hi] subset [0, 1] (radians, < pi/4 used only):
    sin increasing, cos decreasing on [0, pi/2]."""
    s_lo = sin_bounds_point(t_lo)[0]; s_hi = sin_bounds_point(t_hi)[1]
    c_lo = cos_bounds_point(t_hi)[0]; c_hi = cos_bounds_point(t_lo)[1]
    return c_lo + s_lo, c_hi + s_hi

# ---------------------------------------------------------------------------
# Rational rotations and exact chords.
# ---------------------------------------------------------------------------

def rot(m):
    """Half-angle tangent m -> exact (cos, sin) with cos^2 + sin^2 = 1."""
    m = F(m); d = 1 + m * m
    return (1 - m * m) / d, 2 * m / d


def width_of(c, s):
    return abs(c) + abs(s)


def square(px, py, c, s):
    """Vertices of (px,py) + R Q, Q = [-1/2,1/2]^2, counter-clockwise."""
    out = []
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        out.append((px + (c * x - s * y) / 2, py + (s * x + c * y) / 2))
    return out


def chord_x(P, x):
    """Length of {x} x R intersected with the OPEN interior of convex polygon P.
    Zero on supporting lines. Exact for rational data."""
    xs = [v[0] for v in P]
    if not (min(xs) < x < max(xs)):
        return F(0)
    ys = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if x1 == x2:
            continue
        lo, hi = min(x1, x2), max(x1, x2)
        if lo <= x <= hi:
            ys.append(y1 + (x - x1) * (y2 - y1) / (x2 - x1))
    return max(ys) - min(ys)


def chord_y(P, y):
    return chord_x([(v[1], v[0]) for v in P], y)


def chord_profile(c, s, d):
    """Closed-form chord at unsigned offset d for unsigned tilt (c, s), c>=s>=0
    (derived independently: plateau 1/c, sloping (w/2-d)/(cs), zero outside)."""
    d = abs(d); w = c + s
    if s == 0:
        return F(1) if d < F(1, 2) else F(0)
    if d <= (c - s) / 2:
        return 1 / c
    if d < w / 2:
        return (w / 2 - d) / (c * s)
    return F(0)


def unsigned_cs(c, s):
    """Reduce an exact rotation to the unsigned tilt representative c>=s>=0."""
    c, s = abs(c), abs(s)
    return (c, s) if c >= s else (s, c)

# ---------------------------------------------------------------------------
# Exact root isolation for rational half-angle tangents.
# ---------------------------------------------------------------------------

def m_for_width(target, below=True, iters=60):
    """w(m) = (1 - m^2 + 2m)/(1+m^2) is strictly increasing on [0, sqrt2-1].
    Bisection returns a rational m with w(m) <= target (below) or >= target."""
    lo, hi = F(0), F(41421, 100000)  # w(hi) > sqrt2 - tiny > any target used
    wf = lambda m: width_of(*rot(m))
    assert wf(lo) <= target <= wf(hi)
    for _ in range(iters):
        mid = (lo + hi) / 2
        if wf(mid) <= target:
            lo = mid
        else:
            hi = mid
    return lo if below else hi


def tilt_le_9deg(m):
    """Exact certificate that the rotation with half-angle tangent m in
    [0, sqrt2-1] has unsigned tilt <= 9 degrees:  w^2 <= (3+sqrt5)/4
    iff 4w^2-3 <= sqrt5.  (w increasing on [0, pi/4].)"""
    w = width_of(*rot(m))
    x = 4 * w * w - 3
    return Q5(x, -1).sign() <= 0
