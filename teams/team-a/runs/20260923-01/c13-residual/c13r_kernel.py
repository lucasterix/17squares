"""c13r_kernel.py -- exact kernel for worker c13-residual (Team A, run 20260923-01, wave 5).

Standard library only; every certified quantity is a fractions.Fraction or an exact integer.
Contents
  * constants V, s, d, h, gamma (exact);
  * rigorous rational enclosures of pi and of tan(theta/2) for a rational angle theta in degrees
    (alternating series with explicit bracketing, rounded outward);
  * TiltBox: a closed tilt interval [a,b] degrees (0 < a < b <= 45) with outward-rounded
    half-angle tangents tau_lo <= tan(a/2), tau_hi >= tan(b/2); exact rational cos/sin at those
    tangents; monotone bounds used by the chord lower bound;
  * chord_lb: a rigorous lower bound for the chord of a unit square of tilt in a TiltBox on a
    line at offset at most U from its centre (Lemma CHORD in C13_RESIDUAL.md);
  * the certified step functions M (BGA-CURVE), ML (LINE) and HOME of c14-hole-placement,
    read from their JSON files as DATA (degree bins, status PASS; audited SOUND by
    xaudit-c14-hole-placement with an independent kernel).  curve_lb(curve, a, b) returns
    min over t in [a,b] of (max theta over bins containing t), 0 where no bin applies.
"""
from fractions import Fraction as Fr
import json, os

V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s            # 3693/5000
h = s - d                # 4913/20000
gamma = V - 4            # 1689/2500
H2 = h * h
HOME_THETA = Fr(603, 10000)

HERE = os.path.dirname(os.path.abspath(__file__))
C14 = os.path.join(HERE, '..', 'c14-hole-placement')

# ---------------------------------------------------------------- pi and tan(theta/2)
def _atan_bracket(x, n):
    """x rational, 0 < x < 1: returns (lo, hi) with lo <= atan(x) <= hi (alternating series,
    terms decreasing in absolute value; consecutive partial sums bracket the limit)."""
    S = Fr(0); term = x; parts = []
    for k in range(n + 1):
        S += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        parts.append(S)
    a, b = parts[-2], parts[-1]
    return (min(a, b), max(a, b))

def pi_bracket():
    a = _atan_bracket(Fr(1, 5), 30)
    b = _atan_bracket(Fr(1, 239), 12)
    lo = 16 * a[0] - 4 * b[1]
    hi = 16 * a[1] - 4 * b[0]
    assert Fr(314159265358979, 10 ** 14) < lo < hi < Fr(314159265358980, 10 ** 14)
    return lo, hi

PI_LO, PI_HI = pi_bracket()

def _sin_cos_bracket(xlo, xhi, n=14):
    """0 <= xlo <= xhi < 1: brackets of sin and cos valid for every x in [xlo, xhi]
    (sin, cos monotone on [0,1]: sin increasing, cos decreasing).  Alternating Taylor series,
    decreasing terms for x < 1."""
    def sin_br(x):
        S = Fr(0); parts = []
        for k in range(n):
            S += (-1) ** k * x ** (2 * k + 1) / _fact(2 * k + 1)
            parts.append(S)
        return min(parts[-2], parts[-1]), max(parts[-2], parts[-1])
    def cos_br(x):
        S = Fr(0); parts = []
        for k in range(n):
            S += (-1) ** k * x ** (2 * k) / _fact(2 * k)
            parts.append(S)
        return min(parts[-2], parts[-1]), max(parts[-2], parts[-1])
    sl = sin_br(xlo)[0]; sh = sin_br(xhi)[1]
    cl = cos_br(xhi)[0]; ch = cos_br(xlo)[1]
    return sl, sh, cl, ch

_F = {0: 1}
def _fact(n):
    if n not in _F:
        _F[n] = n * _fact(n - 1)
    return _F[n]

def _round_down(x, den=10 ** 15):
    return Fr((x.numerator * den) // x.denominator, den)

def _round_up(x, den=10 ** 15):
    return Fr(-((-x.numerator * den) // x.denominator), den)

def tan_half_deg(theta_deg):
    """theta rational degrees in [0, 90]: returns (lo, hi) with lo <= tan(theta/2) <= hi,
    rounded outward to 1e-15."""
    theta_deg = Fr(theta_deg)
    if theta_deg == 0:
        return Fr(0), Fr(0)
    xlo = theta_deg * PI_LO / 360
    xhi = theta_deg * PI_HI / 360
    sl, sh, cl, ch = _sin_cos_bracket(xlo, xhi)
    assert sl > 0 and cl > 0
    return _round_down(sl / ch), _round_up(sh / cl)

def trig_from_tau(tau):
    """exact rational (cos t, sin t) for t = 2 atan(tau)."""
    q = 1 + tau * tau
    return (1 - tau * tau) / q, 2 * tau / q

class TiltBox:
    """closed tilt interval [a,b] in degrees, 0 < a < b <= 45 (unsigned tilts)."""
    def __init__(self, a, b):
        self.a = Fr(a); self.b = Fr(b)
        assert 0 < self.a < self.b <= 45
        self.tau_lo = tan_half_deg(self.a)[0]     # t(tau_lo) <= a
        self.tau_hi = tan_half_deg(self.b)[1]     # t(tau_hi) >= b
        if self.b == 45:
            self.tau_hi = min(self.tau_hi, tan_half_deg(Fr(45))[1])
        c0, s0 = trig_from_tau(self.tau_lo)     # tilt t0 <= a
        c1, s1 = trig_from_tau(self.tau_hi)     # tilt t1 >= b (t1 <= 45 deg + 1e-12)
        # every t in [a,b] satisfies t0 <= t <= t1, and on [0, 45 deg]:
        #   cos decreasing, sin increasing, w = cos + sin increasing, sin*cos increasing.
        # t1 may exceed 45 deg by < 1e-12 rad only when b = 45; there we clamp the monotone
        # quantities at their 45-degree values (upper bounds stay valid: w <= sqrt2, sin cos <= 1/2).
        self.inv_cos_lo = 1 / c0                 # <= 1/cos t
        self.w_lo = c0 + s0                      # <= w(t)
        if s1 <= c1:                             # t1 <= 45 deg: monotone upper bounds at t1
            self.P_hi = s1 * c1                  # >= sin t cos t
            self.w_hi = c1 + s1                  # >= w(t)
        else:                                    # t1 > 45 deg (only if b = 45): global maxima
            self.P_hi = Fr(1, 2)                 # sin t cos t <= 1/2
            self.w_hi = Fr(141422, 100000)       # w <= sqrt2 < 1.41422
    def __repr__(self):
        return 'TiltBox[%s,%s]' % (self.a, self.b)

def chord_lb(tb, U):
    """Lower bound, valid for every tilt t in tb and every offset |u| <= U, of the length of
    the (open) chord cut by a line at signed distance u from the centre, parallel to a
    coordinate axis, from a unit square of unsigned tilt t (Lemma CHORD)."""
    t2 = (tb.w_lo / 2 - U) / tb.P_hi
    v = min(tb.inv_cos_lo, t2)
    return v if v > 0 else Fr(0)

# ---------------------------------------------------------------- certified step functions
def load_curve(name):
    fn = {'M': 'bga_curve.json', 'ML': 'line_cert.json', 'HOME': 'home_cert.json'}[name]
    D = json.load(open(os.path.join(C14, fn)))
    bins = []
    for b in D['bins']:
        assert b['status'] == 'PASS'
        bins.append((Fr(b['a_deg']), Fr(b['b_deg']), Fr(b['theta'])))
    return bins

CURVES = {k: load_curve(k) for k in ('M', 'ML', 'HOME')}

_CLB = {}
def curve_lb(name, a, b):
    """min over t in [a,b] (degrees) of max{theta : bin [a_i,b_i] contains t}; 0 if some t in
    [a,b] lies in no bin.  Piecewise-constant evaluation at all breakpoints and open pieces."""
    a = Fr(a); b = Fr(b)
    if (name, a, b) in _CLB:
        return _CLB[(name, a, b)]
    _CLB[(name, a, b)] = _curve_lb(name, a, b)
    return _CLB[(name, a, b)]

def _curve_lb(name, a, b):
    bins = CURVES[name]
    pts = sorted({a, b} | {x for bi in bins for x in bi[:2] if a < x < b})
    cand = list(pts) + [(pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1)]
    best = None
    for x in cand:
        v = max([th for (lo, hi, th) in bins if lo <= x <= hi], default=Fr(0))
        best = v if best is None else min(best, v)
    return best

if __name__ == '__main__':
    print('pi in', float(PI_LO), float(PI_HI), float(PI_HI - PI_LO))
    for th in (Fr(1), Fr(12), Fr(45)):
        lo, hi = tan_half_deg(th)
        print('tan(%s/2)' % th, float(lo), float(hi))
    tb = TiltBox(12, Fr(49, 4))
    print(tb, float(tb.inv_cos_lo), float(tb.w_lo), float(tb.P_hi))
    print('M[12,12.25]', curve_lb('M', 12, Fr(49, 4)), 'ML', curve_lb('ML', 12, Fr(49, 4)))
    print('H2', H2, float(H2))

# ---------------------------------------------------------------- tilt sets (envelopes)
from bisect import bisect_right

class TiltSet:
    """The closed interval [a,b] degrees, split into consecutive sub-intervals of width <= step.
    For every t in [a,b] some sub-interval contains t, so
        chord_t(u) >= min over sub-intervals k of chord_lb(sub_k, |u|)
                   >= max(0, min(min_k inv_cos_lo_k, min_k (w_lo_k/2 - U)/P_hi_k)).
    The inner minimum over k of the affine functions (w_lo_k/2 - U)/P_hi_k is evaluated exactly
    through its lower envelope (exact Fractions; breakpoints computed exactly)."""
    def __init__(self, a, b, step=Fr(1, 4)):
        self.a = Fr(a); self.b = Fr(b)
        cuts = [self.a]
        while cuts[-1] < self.b:
            cuts.append(min(self.b, cuts[-1] + Fr(step)))
        self.subs = [TiltBox(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1)]
        self.A = min(tb.inv_cos_lo for tb in self.subs)
        self.w_lo = min(tb.w_lo for tb in self.subs)
        self.w_hi = max(tb.w_hi for tb in self.subs)
        lines = sorted({(tb.w_lo / 2 / tb.P_hi, -1 / tb.P_hi) for tb in self.subs},
                       key=lambda L: (L[1], L[0]))      # (intercept alpha, slope beta<0)
        # Lower envelope on U >= 0 of the affine functions alpha + beta*U (beta < 0).
        # Invariant: cur is the steepest function attaining the minimum at U; then every
        # steeper function is strictly larger at U, so its crossing with cur is > U (asserted),
        # and the envelope follows cur until the smallest crossing (ties: steepest line).
        U = Fr(0)
        m0 = min(al for (al, be) in lines)
        cur = min((L for L in lines if L[0] == m0), key=lambda L: L[1])
        env = [(U, cur[0], cur[1])]
        while True:
            cands = []
            for (al, be) in lines:
                if be < cur[1]:
                    Ux = (al - cur[0]) / (cur[1] - be)
                    assert Ux > U
                    cands.append((Ux, be, al))
            if not cands:
                break
            Ux, be, al = min(cands)
            U, cur = Ux, (al, be)
            env.append((U, al, be))
        self.env = env
        self.env_U = [e[0] for e in env]
    def slope_lb(self, U):
        k = bisect_right(self.env_U, U) - 1
        _, al, be = self.env[k]
        return al + be * U
    def chord_lb(self, U):
        v = min(self.A, self.slope_lb(U))
        return v if v > 0 else Fr(0)

def _selftest_tiltset():
    import random
    ts = TiltSet(Fr(89, 100), Fr(49, 4))
    rnd = random.Random(5)
    for _ in range(300):
        U = Fr(rnd.randrange(0, 700), 1000)
        direct = min(chord_lb(tb, U) for tb in ts.subs)
        assert ts.chord_lb(U) == direct, (U, ts.chord_lb(U), direct)
    return True
