"""xc_constants.py -- own exact check of the constants and elementary inequalities used in
FIFTEEN_CORE_CLOSURE.tex (independent of closure_constants.py; Fraction only).

Transcendental facts are proved from explicit alternating-series bounds (valid for 0 < x <= 1):
  cos x >= 1 - x^2/2,  sin x >= x - x^3/6,  sin y <= y  (y >= 0)                        [TeX: l(1/64) >= 1548095/1572864]
  cos x >= 1 - x^2/2 + x^4/24 - x^6/720,  sin x >= x - x^3/6 + x^5/120 - x^7/5040,
  sin y <= y - y^3/6 + y^5/120                                                              [sharper margin, info]
sqrt2 only through exact squares.  Expected final line: XC-CONSTANTS PASS (n checks).
"""
import json, sys
from fractions import Fraction as Fr

N = [0]
BAD = []


def ok(c, m):
    N[0] += 1
    if not c:
        BAD.append(m)
        print("FAIL", m)


V = Fr(11689, 2500); s = Fr(3937, 4000); g = V - 4; d = V - 4 * s; D = s + d; h = s - d
io = (1 - s) / 2; sg0 = 1 - d / 64; de = sg0 - s
ok((g, d, D, h, io, sg0, de) == (Fr(1689, 2500), Fr(3693, 5000), Fr(34457, 20000), Fr(4913, 20000), Fr(63, 8000),
                                  Fr(316307, 320000), Fr(1347, 320000)), "setting constants as printed in the TeX")
ok(g + d == Fr(7071, 5000) and (g + d) ** 2 == Fr(49999041, 25000000) and (g + d) ** 2 < 2, "(gamma+d)^2 = 49999041/25000000 < 2")
# eps = sqrt2 - gamma - d in (1.356e-5, 1.357e-5):  (g+d+lo)^2 < 2 < (g+d+hi)^2
ok((g + d + Fr(1356, 10**8)) ** 2 < 2 < (g + d + Fr(1357, 10**8)) ** 2, "eps in (1.356e-5, 1.357e-5)")
x = Fr(1, 64)
ell_taylor = (1 - x * x / 2) + (x - x**3 / 6) - 2 * x
ok(ell_taylor == Fr(1548095, 1572864) and ell_taylor - s == Fr(451, 196608000), "l(1/64) >= 1548095/1572864 = s + 451/196608000")
ell_sharp = (1 - x**2 / 2 + x**4 / 24 - x**6 / 720) + (x - x**3 / 6 + x**5 / 120 - x**7 / 5040) - (2 * x - (2 * x)**3 / 6 + (2 * x)**5 / 120)
ok(ell_sharp - s > Fr(738, 10**8), "sharper: l(1/64) - s > 7.38e-6 (info)")
# core lemma identity w*l = 1 - (w-1)^2 (w+1) with l = w - (w^2 - 1): polynomial identity, check at 7 points
for w in [Fr(1), Fr(11, 10), Fr(5, 4), Fr(7, 5), Fr(3, 2), Fr(2), Fr(-3)]:
    ok(w * (w - (w * w - 1)) == 1 - (w - 1) ** 2 * (w + 1), "w*l identity at %s" % w)
# chord >= 1 exactly on |e| <= l/2: w/2 - K = (c+a)/2 - ac = l/2 with l = c + a - 2ac (identity in c, a)
for c, a in [(Fr(3, 5), Fr(4, 5)), (Fr(12, 13), Fr(5, 13)), (Fr(4059, 5741), Fr(4060, 5741))]:
    ok((c + a) / 2 - a * c == (c + a - 2 * a * c) / 2 and (c - a) / 2 <= (c + a - 2 * a * c) / 2 + 0 * c, "chord>=1 threshold identity")
ok(2 * g > 1, "2 gamma > 1: f(w) = w - gamma(w^2-1) decreasing on w >= 1")
ok((g + d) ** 2 < 2, "f >= sqrt2 - gamma > d")
ok(h < d and D - 2 * d == h, "h < d, D - 2d = h")
ok(V - 4 * s == d and 4 * s < V < 5 * s and 4 < V < 5, "4s < V < 5s; gaps [ks, ks+d] of length d")
# boundary columns: (w+f)/2 = w - gamma(w^2-1)/2 >= 1 on [1, sqrt2]: concave, value 1 at w=1, sqrt2 - gamma/2 > 1
ok((1 + g / 2) ** 2 < 2, "sqrt2 - gamma/2 > 1")
ok(s < 1, "(w+f)/2 >= 1 > s")
ok(g < 1, "gamma K < min(a,c) since gamma max(a,c) < 1")
ok(64 * (1 - d) > V, "W2: 64(1-d) > V")
# X-mode component ends
EL = lambda k: k * s + io + (k - 1) * de
ER = lambda k: (k + 1) * s + d - io - (2 - k) * de
Pp = lambda k: k * s + d - io - (3 - k) * de
Pm = lambda k: k * s + io + k * de
for k in (1, 2, 3):
    ok((k - 1) * s + d < EL(k) < k * s + d, "E_L(%d) strictly between (k-1)s+d and ks+d" % k)
    ok(Pm(k - 1) + s == EL(k) and Pp(k - 1) < (k - 1) * s + d, "G_{k-1} = (P+_{k-1}, E_L(k)) covers ((k-1)s+d, E_L(k)), k=%d" % k)
for k in (0, 1, 2):
    ok((k + 1) * s < ER(k) < (k + 2) * s, "E_R(%d) strictly between (k+1)s and (k+2)s" % k)
    ok(Pp(k + 1) == ER(k) and Pm(k + 1) + s > (k + 2) * s, "G_{k+1} = (E_R(k), ...) covers (E_R(k),(k+2)s), k=%d" % k)
for k in (1, 2):
    ok(Pp(k) < k * s + d and Pm(k) + s > (k + 1) * s, "Cki/Ckf adjacent parts: P+_k < ks+d < ks+b, P-_k + s > (k+1)s")
ok(de > 0 and io > 0, "delta0 > 0, iota > 0")
# Prop G' consequences
ok((g + d - io + io) ** 2 < 2 and (d - io + g) ** 2 < 2, "d - iota < sqrt2 - gamma at s")
sp = Fr(12303, 12500); dp = V - 4 * sp; iop = (1 - sp) / 2; dep = 1 - dp / 64 - sp
ok(iop == Fr(197, 25000) and dep == Fr(27, 6400) and dep > 0, "iota', delta0' at s'")
ok(sp <= ell_taylor, "s' <= l(1/64)")
ok((g + dp) ** 2 > 2 and (g + dp - iop) ** 2 < 2, "at s': gamma + d' > sqrt2 (R typing fails) but gamma + d' - iota' < sqrt2 (X typing holds)")
ok(sp - dp < dp - iop < dp, "h' < d' - iota'")
# tilt domain
MMAX = Fr(41422, 100000)
ok((1 + MMAX) ** 2 > 2, "MMAX > sqrt2 - 1")
# SC1 lem:corner and Lemma 6 (central crossing)
ok(V - 2 - 2 * s == Fr(7071, 10000) and 2 * 7071 ** 2 == 99998082 and 2 * 7071 ** 2 < 10 ** 8, "w(V-2-2s) < 1")
ok(2 + g - 2 * s == (g + d) / 2 == 2 * s + d - 2 and V / 2 == 2 * s + d / 2 == 2 + g / 2, "central crossing identities")
ok(2 * ((g + d) / 2) ** 2 < 1, "sqrt2 (gamma+d)/2 < 1")
for j in range(4):
    ok(j * s + d == j + g + (4 - j) * (1 - s) and (j + 1) * s <= j + 1, "C_j inside B_j")
# TA1(c): min(h, f1-d) + min(h, f2-d) > h whenever f1 + f2 > D and f_i >= sqrt2 - gamma > d: checked symbolically:
# if some f_i - d >= h the other term is > 0; else sum = f1 + f2 - 2d > D - 2d = h.  (no arithmetic needed)
# E1 vs V (legacy 60-digit decimal side of E1)
e1 = json.load(open("../../../../../archive/legacy_workspace/candidate_data.json"))
LE1 = Fr(e1["L"])
ok(V - LE1 > Fr(699, 10**7) and V - LE1 < Fr(700, 10**7), "V - L_E1 in (6.99e-5, 7.00e-5)")
ok(V > Fr(73, 16), "V > 73/16")
print("checks:", N[0])
print("XC-CONSTANTS PASS (%d checks)" % N[0] if not BAD else "XC-CONSTANTS FAIL %s" % BAD)
