"""as_kernel.py -- exact rational enclosures used by area-scope (own kernel, no imports of producer code).
pi via Machin with alternating-series brackets; sin/cos via alternating Taylor series with brackets.
All functions return (lo, hi) Fractions with lo <= true value <= hi (proof: alternating series with
terms decreasing in absolute value from the first omitted term on, since |x| <= 1 here)."""
from fractions import Fraction as Fr

V = Fr(11689, 2500)

def _atan_inv(n, terms):
    # arctan(1/n) = sum (-1)^k / ((2k+1) n^(2k+1)); alternating, decreasing
    s = Fr(0)
    for k in range(terms):
        s += Fr((-1) ** k, (2 * k + 1) * n ** (2 * k + 1))
    nxt = Fr(1, (2 * terms + 1) * n ** (2 * terms + 1))
    return (s - nxt, s) if terms % 2 == 0 else (s, s + nxt)

def pi_encl(terms=12):
    a = _atan_inv(5, terms); b = _atan_inv(239, terms)
    return (16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0])

PI = pi_encl()
assert PI[0] < Fr(31415926535897933, 10 ** 16) and PI[1] > Fr(31415926535897931, 10 ** 16) and PI[1] - PI[0] < Fr(1, 10 ** 15)

def rad_encl(deg):
    deg = Fr(deg)
    lo, hi = PI
    return (deg * lo / 180, deg * hi / 180) if deg >= 0 else (deg * hi / 180, deg * lo / 180)

def _sin_series(x, n=14):
    s = Fr(0); t = x
    for k in range(n):
        s += t
        t = -t * x * x / ((2 * k + 2) * (2 * k + 3))
    return s, abs(t)   # remainder bounded by first omitted term (|x|<=1)

def _cos_series(x, n=14):
    s = Fr(0); t = Fr(1)
    for k in range(n):
        s += t
        t = -t * x * x / ((2 * k + 1) * (2 * k + 2))
    return s, abs(t)

def sin_encl_rad(lo, hi):
    """sin on [lo,hi] subset [0, 1] (increasing there)."""
    assert 0 <= lo <= hi <= 1
    a, ea = _sin_series(lo); b, eb = _sin_series(hi)
    return a - ea, b + eb

def cos_encl_rad(lo, hi):
    """cos on [lo,hi] subset [0,1] (decreasing there)."""
    assert 0 <= lo <= hi <= 1
    a, ea = _cos_series(hi); b, eb = _cos_series(lo)
    return a - ea, b + eb

def w_encl(deg):
    """width w(t)=cos t+sin t for t in [0,45] deg; returns (lo,hi). Uses t in rad <= pi/4 < 1."""
    lo, hi = rad_encl(deg)
    s = sin_encl_rad(lo, hi); c = cos_encl_rad(lo, hi)
    # w increasing on [0,45]: lower bound from lo, upper from hi, but we have a joint box; be safe:
    return s[0] + c[0], s[1] + c[1]

def w_lo_hi_mono(deg):
    """tighter: w increasing on [0,pi/4]: w(lo_rad) <= w <= w(hi_rad)."""
    lo, hi = rad_encl(deg)
    sl = _sin_series(lo); cl = _cos_series(lo)
    sh = _sin_series(hi); ch = _cos_series(hi)
    return sl[0] - sl[1] + cl[0] - cl[1], sh[0] + sh[1] + ch[0] + ch[1]

ONE64_DEG_LO = None
def one64_deg_encl():
    # (1/64 rad) in degrees = 180/(64 pi)
    return Fr(180) / (64 * PI[1]), Fr(180) / (64 * PI[0])

if __name__ == '__main__':
    print('pi in', float(PI[0]), float(PI[1]), 'width', float(PI[1] - PI[0]))
    for d in [0, Fr(1, 2), 6, 9, 45]:
        a, b = w_lo_hi_mono(d); print(d, float(a), float(b), float(b - a))
    print('1/64 rad in deg', [float(x) for x in one64_deg_encl()])
