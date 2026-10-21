"""xk.py -- independent exact kernel of the adversary xaudit-c13-residual (Team A, run 20260923-01).

Written from the definitions; imports nothing from the producer (c13-residual).  Standard library.
Every certified quantity is a fractions.Fraction or an exact integer; floats appear only as GUESSES
that are then verified exactly (a failed verification makes the guess safer, never accepts it).

Contents
  * constants V, s, d, h, gamma;
  * pi enclosure from Euler's formula pi/4 = atan(1/2) + atan(1/3) (alternating series);
  * tau_below(a), tau_above(b): rationals with 2 atan(tau) <= a deg, resp. >= b deg, verified
    with an exact atan bracket and the pi enclosure;
  * Tilt(a,b): outward rational rotations t0 <= a, t1 >= b; chord lower bound (Lemma CHORD,
    re-derived in the report) and an inner square (Lemma INNER, own variant: TD computed from the
    exact tangents of the rational rotations t0, phi, t1);
  * exact separating-axis test for positive-area overlap of convex polygons with rational vertices.
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s          # 3693/5000
h = s - d              # 4913/20000
gamma = V - 4          # 1689/2500
H2 = h * h

def band(k):
    """open band C_k = (ks+d, (k+1)s)"""
    return (k * s + d, (k + 1) * s)

# ------------------------------------------------------------------ atan and pi
def atan_bracket(x, n=40):
    """0 < x < 1 rational: (lo, hi) with lo <= atan x <= hi.  Alternating series with terms
    x^(2k+1)/(2k+1) strictly decreasing (x < 1); consecutive partial sums bracket the sum."""
    assert 0 < x < 1
    S = Fr(0); prev = None
    x2 = x * x; p = x
    for k in range(n + 1):
        prev = S
        S = S + (p / (2 * k + 1) if k % 2 == 0 else -p / (2 * k + 1))
        p = p * x2
    return (min(prev, S), max(prev, S))

def _pi():
    a = atan_bracket(Fr(1, 2), 60)
    b = atan_bracket(Fr(1, 3), 45)
    lo = 4 * (a[0] + b[0]); hi = 4 * (a[1] + b[1])
    assert Fr(3141592653589793, 10 ** 15) < lo < hi < Fr(3141592653589794, 10 ** 15)
    return lo, hi

PI_LO, PI_HI = _pi()

def _atan_lo(x):
    return atan_bracket(x, 30)[0]

def _atan_hi(x):
    return atan_bracket(x, 30)[1]

DEN = 2 ** 48

def tau_below(a_deg):
    """rational tau >= 0 with 2 atan(tau) <= a degrees (exact verification)."""
    a = Fr(a_deg)
    if a == 0:
        return Fr(0)
    g = math.tan(math.radians(float(a)) / 2)
    k = 0
    while True:
        tau = Fr(int(g * DEN) - 4 - 2 ** k, DEN)
        if tau <= 0:
            return Fr(0)
        # 2 atan(tau) <= 2 * atan_hi(tau) <= a * PI_LO / 180  implies the claim
        if 2 * _atan_hi(tau) <= a * PI_LO / 180:
            return tau
        k += 1

def tau_above(b_deg):
    """rational tau with 2 atan(tau) >= b degrees (exact verification); b < 90."""
    b = Fr(b_deg)
    g = math.tan(math.radians(float(b)) / 2)
    k = 0
    while True:
        tau = Fr(int(g * DEN) + 4 + 2 ** k, DEN)
        if 2 * _atan_lo(tau) >= b * PI_HI / 180:
            return tau
        k += 1

def cs(tau):
    """exact (cos t, sin t) of t = 2 atan(tau)"""
    q = 1 + tau * tau
    return ((1 - tau * tau) / q, 2 * tau / q)

def tan_full(tau):
    """exact tan(2 atan tau), tau < 1"""
    return 2 * tau / (1 - tau * tau)

_TC = {}
class Tilt:
    """closed unsigned tilt interval [a,b] degrees, 0 <= a < b <= 44."""
    def __init__(self, a, b):
        a = Fr(a); b = Fr(b)
        assert 0 <= a < b <= 44
        self.a, self.b = a, b
        self.t0 = tau_below(a)        # t0 := 2 atan(t0) <= a
        self.t1 = tau_above(b)        # t1 := 2 atan(t1) >= b  (< 45 deg asserted below)
        c0, s0 = cs(self.t0)
        c1, s1 = cs(self.t1)
        assert s1 < c1                # t1 < 45 deg, so all monotonicity statements apply
        self.invcos = 1 / c0          # <= 1/cos t for t in [a,b]
        self.w0 = c0 + s0             # <= w(t)
        self.w1 = c1 + s1             # >= w(t)
        self.P1 = s1 * c1             # >= sin t cos t
        # inner square: rational rotation phi with tau_phi in [t0, t1]
        tm = Fr(round((self.t0 + self.t1) / 2 * 2 ** 24), 2 ** 24)
        assert self.t0 <= tm <= self.t1
        self.tm = tm
        self.cphi, self.sphi = cs(tm)
        T0, Tm, T1 = tan_full(self.t0), tan_full(tm), tan_full(self.t1)
        # for t in [t0, t1]: tan(t - phi) increasing in t, so |tan(t-phi)| <= max of the ends,
        # tan(t1 - phi) = (T1 - Tm)/(1 + T1 Tm) >= 0, tan(phi - t0) = (Tm - T0)/(1 + Tm T0) >= 0
        TD = max((T1 - Tm) / (1 + T1 * Tm), (Tm - T0) / (1 + Tm * T0))
        assert TD >= 0
        self.TD = TD
        self.lam = 1 / (1 + TD)

    def chord_lb(self, U):
        """lower bound of the open axis-parallel chord at offset |u| <= U, any t in [a,b]"""
        v = (self.w0 / 2 - U) / self.P1
        if v > self.invcos:
            v = self.invcos
        return v if v > 0 else Fr(0)

def tilt(a, b):
    key = (Fr(a), Fr(b))
    if key not in _TC:
        _TC[key] = Tilt(*key)
    return _TC[key]

# ------------------------------------------------------------------ exact polygon tests
def rect(cx, cy, n1, n2, a1, a2):
    """vertices of {c + u n1 + v n2 : |u| <= a1, |v| <= a2}"""
    return [(cx + u * n1[0] + v * n2[0], cy + u * n1[1] + v * n2[1])
            for (u, v) in ((-a1, -a2), (a1, -a2), (a1, a2), (-a1, a2))]

def _axes(P):
    n = len(P)
    out = []
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        out.append((y2 - y1, x1 - x2))
    return out

def interiors_meet(P, Q):
    """convex polygons (vertex lists, either orientation, nondegenerate): True iff
    int P and int Q intersect.  Separating axis theorem: disjoint open convex polygons are
    separated by a line parallel to an edge of one of them; the open projections are then
    disjoint (max <= min).  Conversely a separation on some axis gives disjoint interiors."""
    for (ax, ay) in _axes(P) + _axes(Q):
        pp = [ax * x + ay * y for (x, y) in P]
        qq = [ax * x + ay * y for (x, y) in Q]
        if max(pp) <= min(qq) or max(qq) <= min(pp):
            return False
    return True

def square_poly(cx, cy, c, sn):
    """closed unit square with centre (cx,cy), edge directions (c,sn), (-sn,c); c^2+sn^2 = 1"""
    H = Fr(1, 2)
    return rect(cx, cy, (c, sn), (-sn, c), H, H)

if __name__ == '__main__':
    print('pi in [%.17f, %.17f] width %.2e' % (PI_LO, PI_HI, float(PI_HI - PI_LO)))
    for a in (Fr(89, 100), Fr(559, 50), Fr(12), Fr(25, 2), Fr(28)):
        t0 = tau_below(a); t1 = tau_above(a)
        print('a=%s deg: 2atan(tau_lo)=%.12f 2atan(tau_hi)=%.12f' % (a, 2 * math.degrees(math.atan(t0)), 2 * math.degrees(math.atan(t1))))
    T = tilt(Fr(89, 100), 12)
    print('Tilt[0.89,12] TD=%.6f lam=%.6f invcos=%.6f w0=%.6f P1=%.6f' % (T.TD, T.lam, T.invcos, T.w0, T.P1))
    print('XK OK')
