#!/usr/bin/env python3
"""Fresh non-author exact controls for TRIANGLE_PORTS.tex closures (A-026 lens 2).

Written by the tri-closures worker AFTER the analytic review in REPORT.md.
Standard library only; Fraction / exact integers throughout. Never run with -O
(no assert is used as a certificate: every check goes through ok()).

Part 1 (PROVED-support, exact): polynomial identities used by the closures,
  verified as identities in Z[vars] by a tiny exact multivariate polynomial class.
Part 2 (exact): every numeric constant and endpoint evaluation.
Part 3 (COMPUTED sanity, NOT a proof): exact sharpness control at the equality
  configuration, and E1 negative control (all centre triples with pairwise
  distance^2 <= 2 have area >= 1/2) using the 60-digit decimals read as exact
  rationals.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-13/tri-closures/check_closures.py
Expected last line: ALL CHECKS PASS (n = <count>)
"""
from fractions import Fraction as F
import json, os, sys, itertools

FAILS = []
COUNT = [0]


def ok(cond, name):
    COUNT[0] += 1
    if not cond:
        FAILS.append(name)
        print("FAIL:", name)


# ---------------- tiny exact multivariate polynomials ----------------
class P:
    def __init__(self, terms=None):
        self.t = {k: v for k, v in (terms or {}).items() if v != 0}

    @staticmethod
    def var(name):
        return P({((name, 1),): F(1)})

    @staticmethod
    def const(c):
        return P({(): F(c)})

    @staticmethod
    def _mono_mul(a, b):
        d = dict(a)
        for n, e in b:
            d[n] = d.get(n, 0) + e
        return tuple(sorted(d.items()))

    def __add__(self, o):
        o = o if isinstance(o, P) else P.const(o)
        r = dict(self.t)
        for k, v in o.t.items():
            r[k] = r.get(k, 0) + v
        return P(r)

    __radd__ = __add__

    def __neg__(self):
        return P({k: -v for k, v in self.t.items()})

    def __sub__(self, o):
        o = o if isinstance(o, P) else P.const(o)
        return self + (-o)

    def __rsub__(self, o):
        return P.const(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, P) else P.const(o)
        r = {}
        for k1, v1 in self.t.items():
            for k2, v2 in o.t.items():
                k = P._mono_mul(k1, k2)
                r[k] = r.get(k, 0) + v1 * v2
        return P(r)

    __rmul__ = __mul__

    def __pow__(self, n):
        r = P.const(1)
        for _ in range(n):
            r = r * self
        return r

    def iszero(self):
        return not self.t


x, y, z, t, q, r, u, w, K = (P.var(n) for n in "x y z t q r u w K".split())
c, s, g, d, H, a, b, G = (P.var(n) for n in "c s g d H a b G".split())

# 1. numerator simplification in thm:reduction / C_q
ok(((1 + q**2) * (1 + r**2) + (1 - q**2) * (1 - r**2) + 4 * q * r - 2 * (1 + q * r)**2).iszero(),
   "id: (1+q^2)(1+r^2)+(1-q^2)(1-r^2)+4qr = 2(1+qr)^2")
# sin(beta-alpha) numerator: 2r(1-q^2)-2q(1-r^2) = 2(r-q)(1+qr)
ok((2 * r * (1 - q**2) - 2 * q * (1 - r**2) - 2 * (r - q) * (1 + q * r)).iszero(),
   "id: sin(beta-alpha) numerator = 2(r-q)(1+qr)")
# 2. eq:relative: with w = |q-r| (w^2 = (q-r)^2):  (1+qr)(1+qr+w) - (1+q^2)(1+r^2) = w(1+qr-w) + (w^2-(q-r)^2)
ok(((1 + q * r) * (1 + q * r + w) - (1 + q**2) * (1 + r**2)
    - (w * (1 + q * r - w) + (w**2 - (q - r)**2))).iszero(),
   "id: eq:relative numerator h-1 = w(1+qr-w) modulo w^2=(q-r)^2")
# 3. sign proposition, B0 case: (1-u^2)(1+u) - (1+u^2)^2 = u(1-3u-u^2-u^3)
ok(((1 - u**2) * (1 + u) - (1 + u**2)**2 - u * (1 - 3 * u - u**2 - u**3)).iszero(),
   "id: c(1+c+s)/2-1 numerator")
# support sum h_{v,0} = (1+c+|s|)/2 = (1+v)/(1+v^2) for v>=0
ok((((1 + u**2) + (1 - u**2) + 2 * u) - 2 * (1 + u)).iszero(), "id: (1+c+s)/2 = (1+u)/(1+u^2) numerators")
# h_{v,0}-1 = v(1-v)/(1+v^2) ; |s|/(h-1) = 2/(1-v)
ok(((1 + u) - (1 + u**2) - u * (1 - u)).iszero(), "id: h0-1 = u(1-u)/(1+u^2)")
# 4. rotated determinant: U_P V_R - U_R V_P = (xt - yz)(c^2+s^2), frame n1=(c,-s), n2=(s,c)
UR = z * c - t * s; VR = z * s + t * c; UP = x * c - y * s; VP = x * s + y * c
ok((UP * VR - UR * VP - (x * t - y * z) * (c**2 + s**2)).iszero(), "id: rotated determinant")
ok(((UP - UR) * VR + UR * (VR - VP) - (UP * VR - UR * VP)).iszero(), "id: D=(UP-UR)VR+UR(VR-VP)")
# x recovered from rotated coordinates: UP c + VP s = x(c^2+s^2)
ok((UP * c + VP * s - x * (c**2 + s**2)).iszero(), "id: x = U_P c + V_P s")
# |P-R|^2 invariance
ok(((UP - UR)**2 + (VR - VP)**2 - ((x - z)**2 + (y - t)**2) * (c**2 + s**2)).iszero(), "id: G^2+H^2 = |P-R|^2")
# orientation: n2 = J n1 with J(a,b)=(-b,a): J(c,-s) = (s,c)  (checked by hand; det[n1 n2] = c^2+s^2 > 0)
ok(((c * c) - (s * (-s)) - (c**2 + s**2)).iszero(), "id: det[n1,n2] = c^2+s^2 (positive frame)")
# B1-Cr: (1+g)(1+d) - 1 - g H = g(1-H+d) + d
ok(((1 + g) * (1 + d) - 1 - g * H - (g * (1 - H + d) + d)).iszero(), "id: B1Cr rearrangement")
# D = G b - a H with UP = G - a, UR = -a, VR = b, VP = b - H
ok((((G - a) * b - (-a) * (b - H)) - (G * b - a * H)).iszero(), "id: D = Gb - aH")
# 5. prop:owner: (2t+1)[t z (y+1/2)/(t+1/2) - y z] = z (t-y) * ... check: tz(2y+1) - yz(2t+1) = z(t-y)
ok((t * z * (2 * y + 1) - y * z * (2 * t + 1) - z * (t - y)).iszero(), "id: prop:owner final fraction")
# prop:owner rearrangement: (1-x+z)(y+1/2) <= (t-y)(x-1)  <=>  z(y+1/2) <= (x-1)(t+1/2)
lhs = z * (2 * y + 1) - (x - 1) * (2 * t + 1)
ok((lhs - ((1 - x + z) * (2 * y + 1) - (t - y) * (x - 1) * 2)).iszero(), "id: prop:owner rearrangement")
# 6. Cq identity: z - e(1+K(t-y)) = (1-Ky)(z-e) + K(t-D), e=x-1, D=xt-yz
e = x - 1; D = x * t - y * z
ok((z - e * (1 + K * (t - y)) - ((1 - K * y) * (z - e) + K * (t - D))).iszero(), "id: eq:roughq identity")
# 7. budget: D - 1 = e + f + ef - yz
f = t - 1
ok((D - 1 - (e + f + e * f - y * z)).iszero(), "id: budget")
# 8. short-edge sum: (x-z)^2+(t-y)^2 = (x^2+y^2)+(z^2+t^2) - 2(xz+ty)
ok(((x - z)**2 + (t - y)**2 - ((x**2 + y**2) + (z**2 + t**2) - 2 * (x * z + t * y))).iszero(), "id: short-edge sum")
# 9. B1 rewrite: t(1-r^2) - 2zr - (1+|r|) = (t-1) - |r| - t r^2 - 2 z r  (|r| symbol w)
ok((t * (1 - r**2) - 2 * z * r - (1 + w) - ((t - 1) - w - t * r**2 - 2 * z * r)).iszero(), "id: B1 rewrite")
# A1 with q=-v: x(1-v^2) - 2yv - (1+v) = (x-1) - (1+2y)v - x v^2
v = u
ok((x * (1 - v**2) - 2 * y * v - (1 + v) - ((x - 1) - (1 + 2 * y) * v - x * v**2)).iszero(), "id: A1 rewrite")

# ---------------- Part 2: constants ----------------
v0 = F(4, 25)
cmax = (1 - v0**2) / (1 + v0**2); smax = 2 * v0 / (1 + v0**2)
ok(cmax == F(609, 641) and smax == F(200, 641), "c,s at 4/25 = 609/641, 200/641")
ok(F(1, 2) * F(609, 641) - F(9, 8) * F(200, 641) == F(159, 1282), "159/1282")
ok(1 - 3 * v0 - v0**2 - v0**3 == F(7661, 15625) and F(7661, 15625) > 0, "1-3u-u^2-u^3 at 4/25 > 0")
ok((1 - v0) / (1 + v0**2) == F(525, 641) and F(525, 641) >= F(4, 5), "(1-v)/(1+v^2) >= 4/5 at endpoint")
ok(2 / (1 - v0) == F(50, 21), "2/(1-v) = 50/21 at endpoint")
coef = (1 - F(16, 625) - F(8, 25)) / (F(641, 625)**2)
ok(coef == F(255625, 410881) and coef > F(3, 5), "eq:relative coefficient 255625/410881 > 3/5")
ok(1 - F(16, 625) - F(8, 25) > 0, "1+qr-|q-r| > 0 on box")
ok(F(28, 25)**2 > F(5, 4), "(28/25)^2 > 5/4")
ok(F(9, 8)**2 > F(5, 4), "(9/8)^2 > 5/4 (x < 9/8)")
ok(F(3, 4) - F(21, 50) == F(33, 100), "33/100")
ok(1 - 2 * F(33, 100) == F(17, 50), "1-2z > 17/50")
ok(F(17, 50) <= F(4, 5), "17/50 <= 4/5 (B0 gives stronger)")
ok(F(3, 5) * F(50, 17) == F(30, 17) and F(30, 17) < 2, "30/17 < 2")
ok(2 * (F(28, 25) - F(21, 50)) - F(3, 5) == F(4, 5), "Cq brace sup = 4/5 (strict since t<28/25, y>21/50)")
ok(2 * (1 - F(1, 2)) - F(3, 5) > 0, "brace > 0")
ok(F(5, 2) * F(28, 25) == F(14, 5), "14/5")
ok(F(14, 5) * F(1, 3) == F(14, 15) and F(14, 15) < 1, "14/15 < 1")
ok(2 * (F(28, 25) - F(1, 3)) - F(3, 5) == F(73, 75), "73/75")
ok(F(73, 75) * F(5, 4) == F(73, 60) and F(73, 60) <= F(7, 4), "73/60 <= 7/4")
ok(F(3, 5) * F(5, 4) == F(3, 4), "(3/5)(5/4) = 3/4")
ok(F(7, 4) * F(1, 2) == F(7, 8) and F(7, 8) < 1, "7/8 < 1")
ok(F(50, 21) * F(5, 16) == F(125, 168) and F(125, 168) < 1, "125/168 < 1")
ok(F(609 - 100, 641) > 0, "U_P lower bound")
ok(F(1, 2) + F(9, 8) * F(3, 10) == F(67, 80), "67/80 (reduction, not lens 2)")
# monotonicity certificates on [0,4/25] (exact sign of derivative numerators at endpoints; both are
# monotone polynomials there): d/dv (1-v)/(1+v^2) numerator = v^2-2v-1 ; d/du (1-3u-u^2-u^3) = -3-2u-3u^2
for vv in (F(0), v0):
    ok(vv**2 - 2 * vv - 1 < 0, "(1-v)/(1+v^2) decreasing, endpoint %s" % vv)
# v^2-2v-1 is convex, so negativity at both endpoints gives negativity on [0,4/25].

# ---------------- Part 3: exact sharpness and E1 controls (COMPUTED, not proof) ----------------
# Equality configuration (axis-parallel): P=(1,0)->(x,y)=(1,0) is on the y>0 boundary; use
# the master's (0,0),(1,0),(1/2,1): in port coordinates this is central (0,0), P=(1,0), R=(1/2,1)?
# R=(1/2,1) has z=1/2 on the excluded boundary z<1/2 and D = 1: equality sits outside D<1.
xe, ye, ze, te = F(1), F(0), F(1, 2), F(1)
ok(xe * te - ye * ze == 1, "equality config has D = 1 exactly (excluded by strict D<1)")

root = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
path = os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")
with open(path) as fh:
    E = json.load(fh)
cent = [(F(sq["x"]), F(sq["y"])) for sq in E["squares"]]
ok(len(cent) == 17, "E1 has 17 squares")
ntri = 0; minA2 = None
for i, j, k in itertools.combinations(range(17), 3):
    pi, pj, pk = cent[i], cent[j], cent[k]
    d2 = lambda A, B: (A[0] - B[0])**2 + (A[1] - B[1])**2
    if d2(pi, pj) <= 2 and d2(pj, pk) <= 2 and d2(pi, pk) <= 2:
        ntri += 1
        A2 = abs((pj[0] - pi[0]) * (pk[1] - pi[1]) - (pj[1] - pi[1]) * (pk[0] - pi[0]))
        minA2 = A2 if minA2 is None else min(minA2, A2)
        ok(A2 >= 1, "E1 triple %d,%d,%d has twice-area >= 1" % (i, j, k))
print("E1 short triples:", ntri, " min twice-area:", None if minA2 is None else float(minA2))

if FAILS:
    print("FAILED CHECKS:", len(FAILS))
    sys.exit(1)
print("ALL CHECKS PASS (n = %d)" % COUNT[0])
