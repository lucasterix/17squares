"""Diagonal sub-condition of E1's pocket: max_phi W1 = sqrt(g2^2+g3^2) - 1 >= 0, g2 = L-1-Yq (column gap),
g3 = Xr-1 (top gap). Gives th >= th* (FLOAT value + exact polynomial for t* = tan(th*/2))."""
import sympy as sp, mpmath as mp
mp.mp.dps = 40
t = sp.symbols('t')
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
L = (t + 1)*(t + 5)/(1 + 2*t - t**2)
P3 = -s*(L - 2) + c + sp.Rational(3, 2)
P0 = -s*L + 2*c + (c + s)**2/2 + 1
Yq = 1 + (P3 + sp.Rational(1, 2) + s)/c
Xr = (c*(L - 1) - P0 - sp.Rational(1, 2))/s - 1
g2 = sp.factor(sp.together(L - 1 - Yq)); g3 = sp.factor(sp.together(Xr - 1))
print("g2 =", g2); print("g3 =", g3)
D = sp.factor(sp.together(g2**2 + g3**2 - 1))
num = sp.numer(D)
print("numerator of g2^2+g3^2-1 factors:", sp.factor_list(num))
rts = [r for r in sp.Poly(num, t).real_roots() if 0.41 < r < 0.58]
for r in rts:
    tv = sp.N(r, 30); th = 2*mp.atan(mp.mpf(str(tv)))
    Lv = (tv + 1)*(tv + 5)/(1 + 2*tv - tv**2)
    print("t* =", tv, " th* deg =", mp.nstr(th*180/mp.pi, 15), " f(th*) =", sp.N(Lv, 15), " U - f(th*) =", sp.N(sp.Float('4.6755300936045509516341112704831466487671438550159', 50) - Lv, 6))
