"""Independent exact replay of every constant in thm:twoparameter / cor:thirteen.
Own Fraction code; nothing imported from the audited directory."""
from fractions import Fraction as Fr
from decimal import Decimal, getcontext
getcontext().prec = 60

V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4*s
g = V - 4
D = s + d
h = s - d
W = Fr(121, 100)
I = (d, s)

print("EXACT (all Fraction):")
print(" V   =", V, "=", float(V))
print(" s   =", s, "=", float(s))
print(" d   =", d, " expected 3693/5000:", d == Fr(3693, 5000))
print(" g   =", g, " expected 1689/2500:", g == Fr(1689, 2500))
print(" D   =", D, " expected 34457/20000:", D == Fr(34457, 20000))
print(" h   =", h, "=", float(h))
print(" g+d =", g+d, " expected 7071/5000:", g+d == Fr(7071, 5000), "; (g+d)^2 < 2:", (g+d)**2 < 2)
print(" d > 1/sqrt2 (2d^2 > 1):", 2*d*d > 1)
print(" 4s<V<5s:", 4*s < V < 5*s, "; 4<V<5:", 4 < V < 5)
print(" sqrt2-(g+d) margin ~", float(Decimal(2).sqrt() - Decimal(g.numerator)/Decimal(g.denominator) - Decimal(d.numerator)/Decimal(d.denominator)))

# ell(1/64) Taylor lower bound: cos x >= 1-x^2/2, sin x >= x - x^3/6, sin 2x <= 2x
x = Fr(1, 64)
ell_lower = 1 - x - x*x/2 - x**3/6
print(" ell_lower =", ell_lower, "== 1548095/1572864:", ell_lower == Fr(1548095, 1572864))
print(" ell_lower - s =", ell_lower - s, "== 451/196608000:", ell_lower - s == Fr(451, 196608000), "; >0:", ell_lower - s > 0)

# f0 = W - g (W^2 - 1)
f0 = W - g*(W*W - 1)
print(" f0 =", f0, "== 22411351/25000000:", f0 == Fr(22411351, 25000000), "; d<f0<s<1:", d < f0 < s < 1)
print(" 2 f0 - D =", 2*f0 - D, "== 437863/6250000:", 2*f0 - D == Fr(437863, 6250000), "; >0:", 2*f0 - D > 0)
print(" 1/W - (D - f0) =", 1/W - (D - f0), "== 152221/3025000000:", 1/W - (D - f0) == Fr(152221, 3025000000), "; >0:", 1/W - (D - f0) > 0)
print(" concavity endpoint f(1) =", W*0 + 1 - g*0, "(=1) > f0:", 1 > f0)

# strictness lemma in item (6): min(h,f1-d)+min(h,f2-d) > h whenever f1+f2 > D and f_i > d
# Exhaustive over a rational grid (COMPUTED sanity only; the algebra is trivial)
import itertools
bad = 0
grid = [d + Fr(k, 40) * (1 - d) for k in range(0, 41)]  # f in [d, 1]
for f1, f2 in itertools.product(grid, repeat=2):
    if f1 > d and f2 > d and f1 + f2 > D:
        if not (min(h, f1 - d) + min(h, f2 - d) > h):
            bad += 1
print(" strictness grid violations:", bad, "of", len(grid)**2)

# Interval-length lemma (item 5): open A=(alpha,beta) subset [ks,(k+1)s+d], length f>d,
# meets C_k=(ks+d,(k+1)s): |A cap C_k| >= min(h, f-d). Rational grid check with k=0.
bad = 0; tot = 0
for f in grid:
    if not f > d: continue
    for j in range(0, 81):
        alpha = Fr(j, 80) * (D - f)   # alpha in [0, D-f]
        beta = alpha + f
        lo, hi = max(alpha, d), min(beta, s)
        if hi <= lo:  # doesn't meet C_0 -- cannot happen when f>d
            print("  A misses C_0 ?!", f, alpha); bad += 1; continue
        tot += 1
        if not (hi - lo >= min(h, f - d)): bad += 1
print(" T-length lemma grid violations:", bad, "of", tot)

# exact angle threshold, for the eye only
from decimal import Decimal as Dm
import math
thr = math.asin(1.21/math.sqrt(2)) - math.pi/4
print(" tilt threshold (float, eye only): %.9f deg" % math.degrees(thr))
print("EXACT_REPLAY_DONE")
