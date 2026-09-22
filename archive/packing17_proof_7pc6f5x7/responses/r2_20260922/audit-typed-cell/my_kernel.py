"""
INDEPENDENT RATIONAL KERNEL for auditing the typed-cell (gap-band) certificates.
Written from scratch for this audit; imports nothing from either producer.

Differences from both producers (deliberate, for independence):
  * pi from Hutton's formula  pi = 8 atan(1/3) + 4 atan(1/7)   (not Machin),
    cross-checked against Machin computed here too;
  * sin/cos by Taylor with the LAGRANGE remainder |R_N| <= x^N/N!  (not by
    "two consecutive alternating partial sums");
  * w(t) additionally cross-checked through the identity w(t)^2 = 1 + sin(2t)
    with an integer-sqrt rational enclosure;
  * outward rounding to denominator 2**200.

Everything that decides anything is a fractions.Fraction comparison.
Floats appear only inside print statements marked "eye".
"""
from fractions import Fraction as F
from math import isqrt

DEN = 2 ** 200
def rdn(x):
    x = F(x); return F((x.numerator * DEN) // x.denominator, DEN)
def rup(x):
    return -rdn(-x)

# ------------------------------------------------------------------ pi ------
def atan_inv_enclosure(n, N=40):
    """[lo,hi] for atan(1/n), integer n>=2.  Alternating series with strictly
    decreasing terms: partial sums S_N and S_{N+1} bracket the limit."""
    x = F(1, n)
    s = F(0); sums = []
    for k in range(N + 2):
        s += F((-1) ** k, 2 * k + 1) * x ** (2 * k + 1)
        sums.append(s)
    lo, hi = min(sums[-1], sums[-2]), max(sums[-1], sums[-2])
    # sanity: the omitted term really is smaller than the previous one
    assert x ** (2 * (N + 1) + 1) / (2 * (N + 1) + 1) < x ** (2 * N + 1) / (2 * N + 1)
    return rdn(lo), rup(hi)

def pi_hutton():
    a3 = atan_inv_enclosure(3); a7 = atan_inv_enclosure(7)
    return rdn(8 * a3[0] + 4 * a7[0]), rup(8 * a3[1] + 4 * a7[1])

def pi_machin():
    a5 = atan_inv_enclosure(5); a239 = atan_inv_enclosure(239)
    return rdn(16 * a5[0] - 4 * a239[1]), rup(16 * a5[1] - 4 * a239[0])

PI_LO, PI_HI = pi_hutton()
_PM = pi_machin()
assert max(PI_LO, _PM[0]) <= min(PI_HI, _PM[1]), "Hutton and Machin enclosures disjoint!"
assert F(314159265358979, 10**14) < PI_LO < PI_HI < F(314159265358980, 10**14)

# ------------------------------------------------------------- sin/cos ------
def _fact(n):
    r = 1
    for i in range(2, n + 1): r *= i
    return r

def sin_enclosure(x, N=36):
    """x rational, 0 <= x <= 2.  Taylor polynomial of degree N-1 plus Lagrange
    remainder |R_N| <= x^N / N!  (|sin^{(N)}| <= 1)."""
    x = F(x); assert 0 <= x <= 2
    s = F(0)
    for k in range(0, N):
        if k % 2 == 1:
            s += F((-1) ** ((k - 1) // 2)) * x ** k / _fact(k)
    R = x ** N / _fact(N)
    return rdn(s - R), rup(s + R)

def cos_enclosure(x, N=36):
    x = F(x); assert 0 <= x <= 2
    s = F(0)
    for k in range(0, N):
        if k % 2 == 0:
            s += F((-1) ** (k // 2)) * x ** k / _fact(k)
    R = x ** N / _fact(N)
    return rdn(s - R), rup(s + R)

def rad_enclosure(deg):
    d = F(deg); assert d >= 0
    return rdn(d * PI_LO / 180), rup(d * PI_HI / 180)

def sqrt_enclosure(y):
    """[lo,hi] for sqrt(y), y rational >= 0, via integer sqrt at denominator DEN."""
    y = F(y); assert y >= 0
    n = (y * DEN * DEN).numerator // (y * DEN * DEN).denominator   # floor(y*DEN^2)
    r = isqrt(n)                                                    # floor(sqrt(n))
    lo = F(r, DEN)
    hi = F(r + 1, DEN)
    assert lo * lo <= y <= hi * hi
    return lo, hi

_W = {}
def w_enclosure(deg):
    """[lo,hi] for w(deg) = cos+sin, rational deg in [0,45] (degrees).
    Route 1: cos decreasing / sin increasing on [0,pi/2].
    Route 2: w = sqrt(1 + sin(2t)), sin increasing on [0,pi/2].
    The two enclosures must intersect; their intersection is returned."""
    d = F(deg); assert 0 <= d <= 45
    if d in _W: return _W[d]
    rlo, rhi = rad_enclosure(d)
    c_lo = cos_enclosure(rhi)[0]; c_hi = cos_enclosure(rlo)[1]
    s_lo = sin_enclosure(rlo)[0]; s_hi = sin_enclosure(rhi)[1]
    w1 = (rdn(c_lo + s_lo), rup(c_hi + s_hi))
    s2_lo = sin_enclosure(2 * rlo)[0]; s2_hi = sin_enclosure(2 * rhi)[1]
    w2 = (sqrt_enclosure(1 + s2_lo)[0], sqrt_enclosure(1 + s2_hi)[1])
    lo, hi = max(w1[0], w2[0]), min(w1[1], w2[1])
    assert lo <= hi, "the two w routes disagree at %s deg" % d
    _W[d] = (lo, hi)
    return lo, hi

def sin_deg(deg):
    rlo, rhi = rad_enclosure(deg)
    return sin_enclosure(rlo)[0], sin_enclosure(rhi)[1]

def cos_deg(deg):
    rlo, rhi = rad_enclosure(deg)
    return cos_enclosure(rhi)[0], cos_enclosure(rlo)[1]

# ------------------------------------------------- the five quantities ------
def floor_den(x, den=10 ** 6):
    x = F(x); return F((x.numerator * den) // x.denominator, den)

def quantities(delta, a, b, use_eps=True, beta_mode="endpoint", K=64):
    """Rational LOWER bounds for alpha, beta, q, rho, eps of the theorem.
    beta_mode: 'endpoint' uses f(b) (requires the derivative-sign condition,
               which is CHECKED here and raises if it fails);
               'subdiv' uses a K-piece monotone subdivision (no sign condition).
    Returns dict with the bounds and the hypothesis checks."""
    delta, a, b = F(delta), F(a), F(b)
    hyp = {
        "0<=delta<a<=b": 0 <= delta < a <= b,
        "b+delta<=45": b + delta <= 45,
        "2b<=45": 2 * b <= 45,
    }
    assert all(hyp.values()), hyp
    wd = w_enclosure(delta); wa = w_enclosure(a); wb = w_enclosure(b)
    alpha = 1 / wd[1]
    q = 1 / wb[1]
    rho = (1 + w_enclosure(2 * a)[0]) / (2 * wb[1])
    eps = (wa[0] - 1) / 2 if use_eps else F(0)
    # derivative-sign condition  2 sin(delta) < cos(b) - sin(b)   (outward)
    sd = sin_deg(delta); cb = cos_deg(b); sb = sin_deg(b)
    sign_ok = 2 * sd[1] < cb[0] - sb[1]
    hyp["2sin(delta)<cos(b)-sin(b)"] = sign_ok
    if beta_mode == "endpoint":
        assert sign_ok, "derivative-sign condition FAILS; endpoint formula not justified"
        beta = (1 + w_enclosure(b - delta)[0]) / (2 * wb[1])
    else:
        beta = None
        for k in range(K):
            t0 = a + (b - a) * F(k, K); t1 = a + (b - a) * F(k + 1, K)
            v = (1 + w_enclosure(t0 - delta)[0]) / (2 * w_enclosure(t1)[1])
            beta = v if beta is None else min(beta, v)
    return dict(alpha=alpha, beta=beta, q=q, rho=rho, eps=eps, hyp=hyp)

def certify(delta, a, b, target=F(11689, 2500), C1=None, C2=None, **kw):
    Q = quantities(delta, a, b, **kw)
    C1max = min(Q["alpha"], Q["beta"], Q["q"] + Q["eps"], Q["rho"] + Q["eps"])
    C2max = min(Q["alpha"], Q["beta"], Q["q"], Q["rho"])
    if C1 is None: C1 = floor_den(C1max)
    if C2 is None: C2 = floor_den(C2max)
    C1, C2 = F(C1), F(C2)
    checks = {
        "C1<=alpha": C1 <= Q["alpha"], "C1<=beta": C1 <= Q["beta"],
        "C1-eps<=q": C1 - Q["eps"] <= Q["q"], "C1-eps<=rho": C1 - Q["eps"] <= Q["rho"],
        "C2<=alpha": C2 <= Q["alpha"], "C2<=beta": C2 <= Q["beta"],
        "C2<=q": C2 <= Q["q"], "C2<=rho": C2 <= Q["rho"],
        "C1>0": C1 > 0, "C2>0": C2 > 0,
    }
    bound = 1 + 2 * C1 + 2 * C2
    ok_ineq = all(checks.values())
    ok = ok_ineq and bound >= target
    return dict(ok=ok, ok_ineq=ok_ineq, bound=bound, C1=C1, C2=C2, C1max=C1max, C2max=C2max,
                checks=checks, Q=Q)

def eye(x, nd=12):
    """decimal string FOR THE EYE ONLY (never used in a decision)"""
    x = F(x); sgn = "-" if x < 0 else ""; x = abs(x)
    ip = x.numerator // x.denominator; fp = x - ip
    digs = (fp.numerator * 10 ** nd) // fp.denominator
    return "%s%d.%0*d" % (sgn, ip, nd, digs)
