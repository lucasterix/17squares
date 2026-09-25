"""capdef_exact_v1.py -- exact checks for worker capdef (B-20260925-015 rev 1).
Stdlib only, exact Fractions / exact Q(sqrt2). Never run with -O (explicit raises used anyway).
Part 1: every constant of thm:stripcut recomputed exactly.
Part 2: theta=pi/4 family certificate F <= 1/64 (strict) and theta=0 family F <= 0.
No mesh, no scan: only finitely many exact identities / polynomial facts.
"""
from fractions import Fraction as Fr
import json, sys

def need(cond, msg):
    if not cond:
        raise AssertionError(msg)

out = {}
# ---------------- Part 1 ----------------
V = Fr(11689, 2500)
# D = sqrt2 (L-1) < 26/5 for L <= V  <=>  2 (V-1)^2 < (26/5)^2
need(2 * (V - 1) ** 2 < Fr(26, 5) ** 2, "diameter bound")
out["2(V-1)^2"] = str(2 * (V - 1) ** 2); out["(26/5)^2"] = str(Fr(26, 5) ** 2)
# 1/sqrt2 < 99/140  <=>  (99/140)^2 > 1/2
need(Fr(99, 140) ** 2 > Fr(1, 2), "99/140")
# D sin(gamma) <= D gamma < (26/5)(1/22) = 13/55
need(Fr(26, 5) * Fr(1, 22) == Fr(13, 55), "13/55")
s = Fr(99, 140) + Fr(13, 55)
out["99/140+13/55"] = str(s)
need(s < Fr(189, 200) < 1, "189/200")
# 1 - w^2 > 1 - (189/200)^2 = 4279/40000
need(1 - Fr(189, 200) ** 2 == Fr(4279, 40000), "4279")
# 16 sqrt(4279/40000) = 2 sqrt(4279)/25 > 26/5 <=> 4*4279 > 130^2
need(Fr(16) ** 2 * Fr(4279, 40000) == Fr(4 * 4279, 625), "16 sqrt identity")
need(4 * 4279 > 130 ** 2, "2 sqrt4279 > 130")
out["4*4279"] = 4 * 4279; out["130^2"] = 130 ** 2
# margin: the argument would still close for any gamma with (26/5)sin(gamma) < 189/200 - 99/140
out["slack_width"] = str(Fr(189, 200) - s)
# largest rational w0 with 16 sqrt(1-w0^2) >= 26/5: w0^2 <= 1 - (13/40)^2
need(1 - (Fr(13, 40)) ** 2 == Fr(1431, 1600), "w0")
out["part1"] = "all constants verified exactly"

# ---------------- Part 2: exact Q(sqrt2) arithmetic ----------------
class Q2:
    """a + b*sqrt2, a,b Fractions"""
    def __init__(self, a, b=0):
        self.a = Fr(a); self.b = Fr(b)
    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o); return Q2(self.a + o.a, self.b + o.b)
    __radd__ = __add__
    def __neg__(self): return Q2(-self.a, -self.b)
    def __sub__(self, o): return self + (-(o if isinstance(o, Q2) else Q2(o)))
    def __rsub__(self, o): return Q2(o) - self
    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)
    __rmul__ = __mul__
    def __eq__(self, o):
        o = o if isinstance(o, Q2) else Q2(o); return self.a == o.a and self.b == o.b
    def sign(self):
        # sign of a + b sqrt2 exactly
        a, b = self.a, self.b
        if b == 0: return (a > 0) - (a < 0)
        if a == 0: return (b > 0) - (b < 0)
        if a > 0 and b > 0: return 1
        if a < 0 and b < 0: return -1
        # opposite signs: compare a^2 with 2 b^2
        d = a * a - 2 * b * b
        if d == 0: return 0
        return (1 if a > 0 else -1) * (1 if d > 0 else -1)

R2 = Q2(0, 1)          # sqrt2
INV_R2 = Q2(0, Fr(1, 2))  # 1/sqrt2

# theta = pi/4 family.  Parametrisation: sigma in [0,pi/4], t = tan(sigma/2) in [0, sqrt2-1],
# cs = cos sigma = (1-t^2)/(1+t^2), sn = sin sigma = 2t/(1+t^2),
# h = (cs - sn)/(2 sqrt2),  b = (cs + sn)/(2 sqrt2) = sqrt(1/4 - h^2) >= 0.
# Claimed exact identities (checked at rational t below):
#   h^2 + b^2 = 1/4,  F := 1/2 - A_Q - h w_R/2 = h (1/sqrt2 - h - b) = (cs - sn)(1 - cs)/4
#   A_Q = (1/sqrt2 - h)^2,  w_R = 2 (1/sqrt2 + b)   (valid for 0 <= h <= 1/(2 sqrt2))
checked = 0
for t in [Fr(0), Fr(1, 10), Fr(1, 4), Fr(5, 16), Fr(2, 5), Fr(41, 100)]:
    need(t * t + 2 * t - 1 <= 0, "t <= sqrt2 - 1")  # t <= sqrt2-1 <=> t^2+2t-1 <= 0
    cs = (1 - t * t) / (1 + t * t); sn = 2 * t / (1 + t * t)
    h = Q2(0, (cs - sn) / 4)   # (cs-sn)/(2 sqrt2) = (cs-sn) sqrt2/4
    b = Q2(0, (cs + sn) / 4)
    need(h * h + b * b == Q2(Fr(1, 4)), "h^2+b^2")
    need(b.sign() >= 0 and h.sign() >= 0, "signs")
    # h <= 1/(2 sqrt2)  <=> h <= b
    need((b - h).sign() >= 0, "h<=b")
    AQ = (INV_R2 - h) * (INV_R2 - h)
    wR = 2 * (INV_R2 + b)
    F = Q2(Fr(1, 2)) - AQ - h * wR * Fr(1, 2)
    need(F == h * (INV_R2 - h - b), "F form 1")
    need(F == Q2((cs - sn) * (1 - cs) / 4), "F form 2")
    P = 2 * t * t * (1 - 2 * t - t * t) / (1 + t * t) ** 2
    need(F == Q2(P / 4), "F = P/4")
    need(Fr(1, 64) - P / 4 > 0, "F < 1/64 at sample")
    checked += 1
out["pi4_identity_points_checked"] = checked
# Certificate: 1/64 - P/4 = q(t) / (64 (1+t^2)^2), q(t) = 33 t^4 + 64 t^3 - 30 t^2 + 1.
for t in [Fr(k, 7) for k in range(0, 8)]:
    P = 2 * t * t * (1 - 2 * t - t * t) / (1 + t * t) ** 2
    q = 33 * t ** 4 + 64 * t ** 3 - 30 * t ** 2 + 1
    need(Fr(1, 64) - P / 4 == q / (64 * (1 + t * t) ** 2), "q identity (degree-4 poly, 8 points => identity)")
# q(t) >= r(t) := 64 t^3 - 30 t^2 + 1 for t >= 0; r' = 12 t (16 t - 5); min over t>=0 at t=5/16:
rmin = 64 * Fr(5, 16) ** 3 - 30 * Fr(5, 16) ** 2 + 1
need(rmin == Fr(3, 128) and rmin > 0, "r min")
out["r(5/16)"] = str(rmin)
# hence q > 0 on [0, inf) and F < 1/64 strictly on theta = pi/4, 0 < h <= 1/(2 sqrt2).
# For theta=pi/4, 1/(2 sqrt2) <= h < 1/sqrt2: w_R = 2(sqrt2 - h), F = 0 identically.
for hh in [Q2(0, Fr(1, 4)), Q2(0, Fr(3, 10)), Q2(Fr(1, 2)), Q2(Fr(7, 10))]:
    AQ = (INV_R2 - hh) * (INV_R2 - hh)
    wR = 2 * (R2 - hh)
    F = Q2(Fr(1, 2)) - AQ - hh * wR * Fr(1, 2)
    need(F == Q2(0), "F=0 upper range")
# theta = 0: h in (0,1/2]: F = 0; h in [1/2, 1/sqrt2): F = 1/2 - h/2 - h sqrt(h-h^2) <= 0
# <=> (1-h)^2/4 <= h^3 (1-h) <=> 4h^3 + h - 1 >= 0, increasing, = 0 at h = 1/2.
need(4 * Fr(1, 2) ** 3 + Fr(1, 2) - 1 == 0, "theta0 root")
out["theta0"] = "F<=0 (4h^3+h-1>=0 on [1/2,1))"

# ---------------- Region I (0 <= h <= (c-s)/2), all theta in [0,pi/4] ----------------
# Hand proof (CAPDEF.md s.4(iii)): F <= h(1-c)/(2c) <= (c-s)(1-c)/(4c).  With t = tan(theta/2) in [0, sqrt2-1]:
#   1/64 - (c-s)(1-c)/(4c) = p1(t) / (64 (1-t^4)),  p1(t) = 31 t^4 + 64 t^3 - 32 t^2 + 1.
for t in [Fr(k, 9) for k in range(0, 8)]:
    c = (1 - t * t) / (1 + t * t); sn = 2 * t / (1 + t * t)
    lhs = Fr(1, 64) - (c - sn) * (1 - c) / (4 * c)
    need(lhs == (31 * t ** 4 + 64 * t ** 3 - 32 * t ** 2 + 1) / (64 * (1 - t ** 4)), "p1 identity")
def pdiv(a, b):
    # polynomial remainder, coefficient lists high->low, Fractions
    a = a[:]
    while len(a) >= len(b) and any(a):
        f = a[0] / b[0]
        for i in range(len(b)):
            a[i] -= f * b[i]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a
def peval(a, x):
    v = Fr(0)
    for co in a:
        v = v * x + co
    return v
def sturm_count(poly, lo, hi):
    d = len(poly) - 1
    der = [poly[i] * (d - i) for i in range(d)]
    seq = [poly, der]
    while True:
        r = pdiv(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-x for x in r])
    def V(x):
        vals = [peval(q, x) for q in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for i in range(len(vals) - 1) if (vals[i] > 0) != (vals[i + 1] > 0))
    need(peval(poly, lo) != 0 and peval(poly, hi) != 0, "endpoint root")
    return V(lo) - V(hi)
p1 = [Fr(31), Fr(64), Fr(-32), Fr(0), Fr(1)]
nroots = sturm_count(p1, Fr(0), Fr(1))
need(nroots == 0, "p1 has a root in [0,1]")
need(peval(p1, Fr(0)) > 0, "p1(0)>0")
out["regionI_p1_roots_in_[0,1]"] = nroots
# same Sturm check for the theta=pi/4 polynomial q (redundant with the r(t) argument)
q = [Fr(33), Fr(64), Fr(-30), Fr(0), Fr(1)]
need(sturm_count(q, Fr(0), Fr(1)) == 0, "q root")
out["pi4_q_roots_in_[0,1]"] = 0
out["status"] = "PASS"
json.dump(out, sys.stdout, indent=1, sort_keys=True)
sys.stdout.write("\n")
