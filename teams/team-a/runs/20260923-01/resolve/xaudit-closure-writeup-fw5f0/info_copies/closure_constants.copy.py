#!/opt/homebrew/bin/python3
"""closure_constants.py -- exact checks of every numerical constant quoted in
FIFTEEN_CORE_CLOSURE.tex (worker closure-writeup, Team A run 20260923-01).

Own code; fractions.Fraction and integers only. Each check is an exact rational
(in)equality; square roots are handled by squaring nonnegative quantities, and
sqrt2 appears only through the exact test x^2 < 2 or x^2 > 2.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/closure_constants.py
Expected last line: CLOSURE CONSTANTS: ALL PASS (<n> checks)
"""
from fractions import Fraction as F
import sys

N = [0]
BAD = []


def ok(cond, name):
    N[0] += 1
    if not cond:
        BAD.append(name)
        print('FAIL', name)


V = F(11689, 2500)
s = F(3937, 4000)
gamma = V - 4
d = V - 4 * s
D = s + d
h = s - d
iota = (1 - s) / 2
sigma0 = 1 - d / 64
delta0 = sigma0 - s
MMAX = F(41422, 100000)

ok(gamma == F(1689, 2500), 'gamma = 1689/2500')
ok(d == F(3693, 5000), 'd = 3693/5000')
ok(D == F(34457, 20000), 'D = 34457/20000')
ok(h == F(4913, 20000), 'h = s - d = 4913/20000')
ok(iota == F(63, 8000), 'iota = 63/8000')
ok(sigma0 == F(316307, 320000), 'sigma0 = 316307/320000')
ok(delta0 == F(1347, 320000), 'delta0 = 1347/320000 > 0')
ok(gamma + d == F(7071, 5000), 'gamma + d = 7071/5000')
ok((gamma + d) ** 2 < 2, '(gamma+d)^2 < 2  (eps = sqrt2 - gamma - d > 0)')
ok(7071 ** 2 * 2 < 2 * 5000 ** 2 * 2 and 2 * 7071 ** 2 == 99998082, '2*7071^2 = 99998082 < 10^8')
ok(V - 2 - 2 * s == F(7071, 10000), 'V - 2 - 2s = 7071/10000')
ok(V / 2 == 2 * s + d / 2 and V / 2 == 2 + gamma / 2, 'V/2 = 2s + d/2 = 2 + gamma/2')
ok(2 + gamma - 2 * s == (gamma + d) / 2 and 2 * s + d - 2 == (gamma + d) / 2, 'central crossing identities')
# eps bounds: sqrt2 in (1414213562/10^9, 1414213563/10^9)
lo, hi = F(1414213562, 10 ** 9), F(1414213563, 10 ** 9)
ok(lo ** 2 < 2 < hi ** 2, 'sqrt2 enclosure')
ok(lo - gamma - d > F(1356, 10 ** 8) and hi - gamma - d < F(1357, 10 ** 8), 'eps in (1.356e-5, 1.357e-5)')
# core-side window: s <= l(1/64); master's Taylor lower bound
ell_lo = 1 - F(1, 64) - F(1, 2 * 64 ** 2) - F(1, 6 * 64 ** 3)
ok(ell_lo == F(1548095, 1572864), 'Taylor bound l(1/64) >= 1548095/1572864')
ok(ell_lo > s and ell_lo - s == F(451, 196608000), 'margin l_lo - s = 451/196608000 > 0')
ok(4 * s < V < 5 * s and 4 < V < 5, '4s < V < 5s, 4 < V < 5')
# alternate scale s'
sp = F(12303, 12500)
dp = V - 4 * sp
ok(sp <= ell_lo, "s' <= 1548095/1572864")
ok((gamma + dp) ** 2 > 2, "(gamma + d')^2 > 2 at s' (gap hiding possible for R)")
ok(F(1, 2) * (1 - sp) == F(197, 25000), "iota' = 197/25000")
ok((1 - dp / 64) - sp == F(27, 6400), "delta0' = 27/6400")
# type-reduction facts
ok(h < d, 'h < d')
ok(D - 2 * d == h and V - 4 * s == d, 'D - 2d = h; complement pieces of the bands have length d')
ok(d < hi - gamma, 'd < sqrt2 - gamma (lower bound of f)')
ok(gamma / 2 < s and gamma / 2 < d, 'gamma/2 < d < s')
ok(2 * gamma > 1, '2 gamma > 1 (f decreasing in w on [1, sqrt2])')
# (w+f)/2 >= 1 on [1, sqrt2]: g(w) = w - gamma (w^2-1)/2 concave, g(1) = 1, g(sqrt2) = sqrt2 - gamma/2 > 1
ok(lo - gamma / 2 > 1, 'sqrt2 - gamma/2 > 1  (boundary-column lemma)')
# poke bound: gamma * max(a, c) <= gamma < 1 ; and gamma*K < min(a,c) since K = a c, gamma*a*c < min(a,c)
ok(gamma < 1, 'gamma < 1 (poke depth p <= gamma K < min(a,c))')
# Prop G margin at s: (sqrt2 - gamma) - (d - iota) > iota  <=>  eps > 0
ok(lo - gamma - (d - iota) > iota, 'fat length exceeds d - iota by more than iota at s')
ok(d - iota < lo - gamma, "d - iota < sqrt2 - gamma at s")
ok(dp - F(197, 25000) < lo - gamma, "d' - iota' < sqrt2 - gamma at s'")
# tilt domain
ok(MMAX ** 2 + 2 * MMAX - 1 > 0, 'MMAX > sqrt2 - 1')
ok(F(4142, 10000) ** 2 + 2 * F(4142, 10000) - 1 < 0, '4142/10000 < sqrt2 - 1')
# SC1 corollary constants
fw = lambda w: w - gamma * (w * w - 1)
q2 = F(141421356, 10 ** 8)
ok(fw(F(1041, 1000)) + q2 - gamma - D == F(571691, 2500000000), 'SC1 corollary (a) margin')
ok(2 * fw(F(6311, 5000)) - D == F(2727731, 31250000000), 'SC1 corollary (b) margin')
# TA1 corollary cor:thirteen margins
W = F(121, 100)
f0 = fw(W)
ok(2 * f0 - D == F(437863, 6250000), 'cor:thirteen margin 1')
ok(1 / W - (D - f0) == F(152221, 3025000000), 'cor:thirteen margin 2')
# Corollary A1 / Lemma 6 margin: 1 - (gamma+d)/sqrt2 > 0 <=> (gamma+d)^2 < 2 (already); rho < (1-d)/2
ok(F(1, 10) < (1 - d) / 2, 'rho = 1/10 < (1-d)/2')
ok(F(1, 10) < gamma / 2 and F(1, 10) < 3 * s - V / 2, 'rho < gamma/2, rho < 3s - V/2')
# neighbouring-crossing value quoted in CORE_PLUS: |(gamma + 2 iota, 2s + d - 2)| < 1
ok((gamma + 2 * iota) ** 2 + (2 * s + d - 2) ** 2 < 1, 'Lemma 6* corner at X=s, Y=2s+d has width < 1')
# W2: 64(1-d) > V (second normal impossible)
ok(64 * (1 - d) > V, '64(1-d) > V')
# Y4 extras reproduced by verify-x5-repair: 3 iota + 6 delta0 and 3 iota + 2 delta0
ok(3 * iota + 6 * delta0 == F(7821, 160000) and 3 * iota + 2 * delta0 == F(5127, 160000), 'Y4 extras')
# C_k inside the open windows (j + gamma, j + 1): j s + d = j + gamma + (4 - j)(1 - s)
for j in range(4):
    ok(j * s + d == j + gamma + (4 - j) * (1 - s) and (j + 1) * s <= j + 1, 'C_%d inside B_%d' % (j, j))
# SC1 lem:corner facts
for r in (0, 1, 2):
    ok((r + 1) * s + d - 1 - (r + gamma) == (3 - r) * (1 - s) and (r + 1) * s + d - (r + 2) < 0,
       'lem:corner window facts r=%d' % r)
# E1 vs V
# uses the recorded decimal U ~ 4.67553009360455 (PROBLEM.tex / STATUS.md), enclosure (4.67553009, 4.67553010)
U_lo, U_hi = F(467553009, 10 ** 8), F(467553010, 10 ** 8)
ok(U_hi < V and V - U_hi >= F(699, 10 ** 7), 'V - U >= 6.99e-5 given U in (4.67553009, 4.67553010)')
ok(V == F(11689, 2500) and V > F(73, 16), 'V > 73/16 = 4.5625')

print('checks:', N[0])
print('CLOSURE CONSTANTS: ALL PASS (%d checks)' % N[0] if not BAD else 'CLOSURE CONSTANTS: FAIL %s' % BAD)
sys.exit(0 if not BAD else 1)
