"""s1j_analytic.py -- exact check of the hand proof of Lemma S1J-78 (Team A run 20260924-18, consumer-design-v2).

Independent of s1j_prop.py (no propagation, no cells): it evaluates the rational inequalities of the written proof
(REPORT section 3.2).  Fractions only; square roots enter only through rational bounds q with q^2 <= X (so q <=
sqrt X) chosen by integer square roots, each direction stated at its use.

Tokens A=(0,2), B=(0,3), C=(1,3) of si12, T1 and T0 at the INNERWIT78 poses, any L <= V.
Claim: no centres pA, pB, pC in the Fix boxes (at V) satisfy
   |pA - z1| >= R1,  |pC - z0| >= R0,  |pA - pB| >= 1,  |pB - pC| >= 1,
where R_i = (1 + W_i)/2 and W_i is the rational lower bound of w(t_i - 1/64) (s1j_prop.w_lower, recomputed here).
Usage: python3 s1j_analytic.py   -> S1J ANALYTIC PASS / FAIL
"""
from fractions import Fraction as Fr
from math import isqrt

import v2_geom as g

ok = True


def chk(c, msg):
    global ok
    print(("PASS " if c else "FAIL ") + msg)
    ok = ok and bool(c)


def sqrt_lo(X, den=10 ** 12):
    """Rational q <= sqrt(X), X >= 0."""
    X = Fr(X)
    assert X >= 0
    q = Fr(isqrt(X.numerator * den * den // X.denominator), den)
    assert q * q <= X
    return q


def w_lo(m):
    c, a = g.frame(m, 1)
    e = g.EPS
    assert c > a > 0
    return (c + a) * (1 - e * e / 2) - (c - a) * e


R = [(1 + w_lo(g.W_M[i])) / 2 for i in range(2)]
R2 = [r * r for r in R]
z0, z1 = g.W_Z
L = g.V
XA, YA = g.centre_range(0, L), g.centre_range(2, L)
XB, YB = g.centre_range(0, L), g.centre_range(3, L)
XC, YC = g.centre_range(1, L), g.centre_range(3, L)
T = YB[1]
chk(T == YC[1] == L - g.HALF, "top of the (0,3) and (1,3) centre boxes is T = V - 1/2 = %s" % T)
chk(XA[0] == XB[0] == g.HALF, "left of the (0,2) and (0,3) centre boxes is 1/2")
print("INFO R0 = %.7f, R1 = %.7f (lower bounds of (1+w(t_i-1/64))/2)" % (R[0], R[1]))

# ---- Step 1: (0,2) is pinned near its upper-left corner by T1.
# For pA in its box: x <= XA[1] < z1x and y >= YA[0] > z1y, so |pA - z1|^2 <= (z1x - x)^2 + (YA[1] - z1y)^2
# and <= (z1x - XA[0])^2 + (y - z1y)^2.  Hence y - z1y >= sqrt(R1^2 - (z1x - 1/2)^2) =: qy (lower bound used
# below as y >= yA_min := z1y + q with q <= that sqrt: a SAFE (smaller) lower bound), and
# x <= z1x - sqrt(R1^2 - (YA[1]-z1y)^2) <= z1x - q' =: xA_max for q' <= sqrt (SAFE larger upper bound).
chk(XA[1] < z1[0] and YA[0] > z1[1], "(0,2) box lies up-left of z1")
chk(R2[1] - (z1[0] - XA[0]) ** 2 > 0 and R2[1] - (YA[1] - z1[1]) ** 2 > 0, "step-1 radicands positive")
yA_min = z1[1] + sqrt_lo(R2[1] - (z1[0] - XA[0]) ** 2)
xA_max = z1[0] - sqrt_lo(R2[1] - (YA[1] - z1[1]) ** 2)
chk(YA[0] <= yA_min <= YA[1] and XA[0] <= xA_max <= XA[1],
    "F02 inside [1/2, %.6f] x [%.6f, %.6f]" % (xA_max, yA_min, YA[1]))

# ---- Step 2: (1,3) is pinned near its upper-left corner by T0.
# For pC: y >= YC[0] > z0y, so |pC - z0|^2 <= (x - z0x)^2 + (T - z0y)^2, hence |x - z0x| >= sqrt(R0^2 - (T-z0y)^2);
# since XC[1] - z0x < that root, x <= z0x - sqrt(...) <= z0x - q =: xC_max.  Then z0x - x <= z0x - XC[0] gives
# y >= z0y + sqrt(R0^2 - (z0x - XC[0])^2) >= z0y + q'' =: yC_min.
chk(YC[0] > z0[1], "(1,3) box lies above z0")
rad = R2[0] - (T - z0[1]) ** 2
chk(rad > 0, "step-2 radicand positive")
q = sqrt_lo(rad)
chk((XC[1] - z0[0]) < q, "no point of the (1,3) box right of z0 is far enough: XC_hi - z0x < sqrt(...)")
xC_max = z0[0] - q
chk(XC[0] <= xC_max <= XC[1], "xC_max = %.6f in the box" % xC_max)
chk(z0[0] - XC[0] > 0 and R2[0] - (z0[0] - XC[0]) ** 2 > 0, "step-2 second radicand positive")
yC_min = YC[0]
yC_min = max(yC_min, z0[1] + sqrt_lo(R2[0] - (z0[0] - XC[0]) ** 2))
chk(yC_min <= T, "F13 inside [%.6f, %.6f] x [%.6f, %.6f]" % (XC[0], xC_max, yC_min, T))

# ---- Step 3: (0,3) has no admissible position.
# pB = (1/2 + u, v), u in [0, XB[1]-1/2], v in [YB[0], T].
# maxdist(pB, F02)^2 <= max(u, xA_max - 1/2 - u)^2 + (v - yA_min)^2       (v >= YB[0] > YA[1])
# maxdist(pB, F13)^2 <= (A - u)^2 + m(v)^2,  A = xC_max - 1/2,  m(v) = max(T - v, v - yC_min) if v >= yC_min else T - v
# (XB[1] < XC[0], so the x-part is xC_max - x_B).  Both must be >= 1.
chk(YB[0] > YA[1], "(0,3) box lies above the (0,2) box")
chk(XB[1] < XC[0], "(0,3) box lies left of the (1,3) box")
A = xC_max - g.HALF
c0 = T - yA_min                     # largest possible v - yA_min
e = T - yC_min
dA = xA_max - g.HALF
chk(c0 < 1 and dA * dA + c0 * c0 < 1,
    "branch u < dA/2 impossible: dA^2 + c0^2 = %.6f < 1 (so u^2 >= 1 - (v - yA_min)^2 >= 1 - c0^2)" %
    float(dA * dA + c0 * c0))
# Case v >= yC_min: m(v) <= e, so (A-u)^2 >= 1 - e^2 needs u <= A - sqrt(1-e^2); but u >= sqrt(1 - c0^2).
q2 = sqrt_lo(1 - c0 * c0)           # q2 <= sqrt(1-c0^2) <= u
chk(A - q2 >= 0 and (A - q2) ** 2 < 1 - e * e,
    "case v >= yC_min: (A - u)^2 <= (A - q2)^2 = %.6f < 1 - e^2 = %.6f" % ((A - q2) ** 2, 1 - e * e))
chk(XB[1] - g.HALF < A, "u <= A throughout, so A - u >= 0")
# Case v in [YB[0], yC_min]: u >= phi(a), A - u >= phi(b), a = v - yA_min, b = T - v, a + b = c0, a,b in [0,1).
# phi(a) + phi(c0 - a) is concave in a, so its minimum on [a1, a2] is at an endpoint.
a1, a2 = YB[0] - yA_min, yC_min - yA_min
chk(0 <= a1 <= a2 <= c0 < 1 and c0 - a1 < 1, "case v <= yC_min: a in [%.6f, %.6f], b = c0 - a in [0,1)" % (a1, a2))
for a in (a1, a2):
    s = sqrt_lo(1 - a * a) + sqrt_lo(1 - (c0 - a) ** 2)   # lower bound of phi(a) + phi(b)
    chk(s > A, "endpoint a = %.6f: phi(a) + phi(c0-a) >= %.6f > A = %.6f" % (a, s, A))

# ---- consistency: the proof never uses the typing rows, XR, T2 or any token tilt beyond |tau| <= 1/64.
print("S1J ANALYTIC PASS" if ok else "S1J ANALYTIC FAIL")
