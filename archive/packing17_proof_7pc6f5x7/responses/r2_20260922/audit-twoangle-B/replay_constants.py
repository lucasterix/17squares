"""Independent Fraction replay of every constant in thm:twoparameter / cor:thirteen.
Written by auditor B; imports nothing from the producer."""
from fractions import Fraction as F

L = F(11689, 2500); s = F(3937, 4000); d = L - 4*s; g = L - 4; D = s + d; W = F(121, 100)
h = s - d
print("L", L, "s", s, "d", d, "gamma", g, "D", D, "h=s-d", h)
assert d == F(3693, 5000) and g == F(1689, 2500) and D == F(34457, 20000)

# (4) core hypotheses at the enlarged container
assert 4 < L < 5
assert 4*s < L < 5*s, (4*s, L, 5*s)
print("4s,L,5s:", 4*s, L, 5*s, " I=(d,s) length h =", h, float(h))
# ell(1/64) >= 1 - x - x^2/2 - x^3/6 (Taylor: cos x>=1-x^2/2, sin x>=x-x^3/6, sin2x<=2x, all valid for x>=0)
x = F(1, 64)
ell_low = 1 - x - x*x/2 - x**3/6
assert ell_low == F(1548095, 1572864)
assert ell_low - s == F(451, 196608000) > 0
print("ell(1/64) lower bound - s =", ell_low - s)
# ell is nonincreasing so any tilt<=1/64 has ell(t)>=ell(1/64)>=s: core hypotheses OK.

# (1)/(3) gamma + d < sqrt 2  exactly, and sqrt2 - gamma > d  (f_i >= sqrt2 - gamma > d)
assert g + d == F(7071, 5000) and (g + d)**2 < 2
print("(gamma+d)^2 =", (g+d)**2, " 2-(gamma+d)^2 =", 2 - (g+d)**2)
# also sqrt2 - gamma < 1  (so the min of f on [1,sqrt2] is the right endpoint): gamma > sqrt2-1 <=> (gamma+1)^2 > 2
assert (g + 1)**2 > 2
# f(w) = w - g (w^2 - 1) is concave (f'' = -2g < 0) ; also strictly decreasing on [1,sqrt2] since f'(w)=1-2gw<0 for w>=1 iff 2g>1
assert 2*g > 1
print("2*gamma =", 2*g, "> 1 so f is strictly decreasing on [1, sqrt2]; f<=1 there")

# (3) f0 and both margins
f0 = W - g*(W*W - 1)
assert f0 == F(22411351, 25000000), f0
assert d < f0 < s < 1
m1 = 2*f0 - D
m2 = 1/W - (D - f0)
assert m1 == F(437863, 6250000) and m1 > 0
assert m2 == F(152221, 3025000000) and m2 > 0
print("f0 =", f0, float(f0))
print("margin1 = 2 f0 - D =", m1, float(m1))
print("margin2 = 1/W - (D - f0) =", m2, float(m2))
# f0 - d vs h : which branch of min(h, f_i - d) applies for the corollary
print("f0 - d =", f0 - d, float(f0-d), " h =", float(h), " min(h,f0-d)*2 - h =", float(2*min(h, f0-d) - h))
assert 2*min(h, f0 - d) > h

# p_12 >= 1/W: numerator 1+|cos|+|sin| >= 2 because |c|+|s| >= c^2+s^2 = 1 for |c|,|s|<=1. Denominator <= 2W.
# Centre box nonempty: f_i <= 1 < D.
assert 1 < D
# Sanity: D - f0 vs 1/W
print("D - f0 =", D - f0, float(D - f0), "  1/W =", 1/W, float(1/W))

# Enlarged range check: the corollary allows L' <= 11689/2500 and enlarges. For L' itself (not used), 4s<L' fails for L'<3.937,
# but the proof only uses the enlarged L. Record the exact threshold below which the ORIGINAL L' would violate 4s<L':
print("4s =", 4*s, float(4*s), "; original L' in [4.5625, 11689/2500] always > 4s")
print("ALL EXACT CHECKS PASSED (auditor B replay)")
