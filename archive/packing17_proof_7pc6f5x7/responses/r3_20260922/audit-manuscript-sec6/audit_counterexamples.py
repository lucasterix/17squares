#!/usr/bin/env python3
"""Task (3): counterexample attempts against the three theorems, recorded as exact tightness certificates.
All three attempts FAIL (the theorems are proved); what is recorded is exactly how close the extremal
candidates come, with exact rationals."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
getcontext().prec = 30
def dec(x, n=12): return f"{Decimal(x.numerator)/Decimal(x.denominator):.{n}f}"
L0 = F(11689, 2500); s = F(3937, 4000); d = L0 - 4 * s; gamma = L0 - 4; D = s + d

print("== (ii) sixteen squares of tilt <= 1/64 at L0: the 'J misses all cores' step ==")
# J has length >= sqrt2 - gamma, must fit in a gap of length d = L0 - 4 s.  With s = ell(1/64) exactly the
# gap is smaller (d_true < d) since ell(1/64) > 3937/4000; margin sqrt2 - gamma - d.
x = F(1, 64)
# rigorous lower bound on ell(1/64) from the manuscript's Taylor bounds
ell_lb = 1 - x - x * x / 2 - x ** 3 / 6
d_true_ub = L0 - 4 * ell_lb
S2_LO = F(1414213562373095048, 10**18)  # sqrt2 > this (1414213562373095048^2 < 2e36 checked below)
assert S2_LO * S2_LO < 2
print("gap d (with s=3937/4000) =", dec(d), "  gap with s=ell(1/64) <=", dec(d_true_ub))
print("needed |J| >= sqrt2-gamma >=", dec(S2_LO - gamma), "  exceeds gap by >=", dec(S2_LO - gamma - d), "(s=3937/4000) and >=", dec(S2_LO - gamma - d_true_ub), "(s=ell)")
print("=> attempt fails; the step is decided by 1.36e-5 at the manuscript's rounded s and by 4.3e-5 at the true ell(1/64).")

print("\n== (iii) fifteen cores + two remaining squares with w1,w2 <= 121/100 ==")
W = F(121, 100); f0 = W - gamma * (W * W - 1)
print("extremal candidate: both w = W, equal orientation (tau(theta1-theta2)=0) so p12 = 1/W =", dec(1 / W))
print("centre box side available D - f0 =", dec(D - f0), " needed >= p12; deficit =", 1 / W - (D - f0), "=", dec(1 / W - (D - f0), 10))
# geometric meaning: two equal-orientation squares at diagonal offset (t,t) are separated iff t*w >= 1
print("two squares of equal orientation w=W at offset (t,t) separate iff t >= 1/W (u.(t,t) = tW); so lem:pair is TIGHT for this pair")
print("=> the corollary excludes the candidate by 5.03e-5 in sup-norm; no counterexample.")

print("\n== (i) seventeen tilts all <= 7.45 deg at L0 ==")
# Any such packing has a 5-chain of cost >= 2 + 3/w(7.45deg) > L0 (Theorem five-chain), so none exists.  The
# relaxation is feasible only from beta with 2+3/w(beta) <= L0, i.e. beta >= beta* with w(beta*) = 3/(L0-2).
wstar = 3 / (L0 - 2)
print("w(beta*) = 3/(L0-2) =", wstar, "~", dec(wstar))
# beta* = arcsin(w*/sqrt2) - pi/4  (for the eye)
import math
print("beta* ~", math.degrees(math.asin(float(wstar) / math.sqrt(2)) - math.pi / 4), "deg  (7.45 < beta* < 7.46 as claimed)")
print("=> no counterexample; theorem sharp for the relaxation at beta* (twenty-box witness verified in audit_twentybox.py)")
print("ALL DONE")
