"""rev-b3: own exact (sympy, rational) re-derivation of Prop. exact (i),(iv) and of the diagonal polynomial."""
import sympy as sp, time
t, w = sp.symbols('t w')
T0 = time.time()
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
L = (t + 1)*(t + 5)/(1 + 2*t - t**2)
# check f(th) = (3+2c+3s)/(c+s)
assert sp.simplify((3 + 2*c + 3*s)/(c + s) - L) == 0
P3 = -s*(L - 2) + c + sp.Rational(3, 2)
P8 = -s*(L - 1) + 2*c + sp.Rational(3, 2)
P0 = -s*(L - (c + s)/2) + c*(2 + (c + s)/2) + 1
Yq = (P3 + sp.Rational(1, 2) + s)/c + 1
Xr = (c*(L - 1) - P0 - sp.Rational(1, 2))/s - 1
g2 = sp.factor(sp.simplify(L - 1 - Yq)); g3 = sp.factor(sp.simplify(Xr - 1))
print("g2 =", g2, "  g3 =", g3)
assert sp.simplify(g2 - 2*t**2/(1 - t**2)) == 0 and sp.simplify(g3 - t*(t + 1)**2/(1 + t**2)) == 0
cp = (1 - w**2)/(1 + w**2); spp = 2*w/(1 + w**2)
sig = spp*c - cp*s; kap = cp*c + spp*s
H = sp.Rational(1, 2)
alo = cp + spp*Yq + H; ahi = cp*Xr + spp*(L - 1) - H; bhi = -spp + cp*(L - 1) - H
W1 = sp.together(ahi - alo); W2 = sp.together(sig*(alo + H) + kap*(bhi - H) - P8 - H)
N1, D1 = sp.fraction(sp.factor(W1)); N2, D2 = sp.fraction(sp.factor(W2))
N1 = sp.Poly(sp.expand(N1), t, w); N2 = sp.Poly(sp.expand(N2), t, w)
print("deg N1 (t,w):", N1.degree(t), N1.degree(w), " deg N2:", N2.degree(t), N2.degree(w))
R = sp.resultant(N1.as_expr(), N2.as_expr(), w)
Rf = sp.factor(R)
print("Res_w factored:", Rf)
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PTe = sum(a*t**(18 - i) for i, a in enumerate(PT))
q, r = sp.div(sp.Poly(R, t), sp.Poly(PTe, t))
print("PT divides Res:", r.is_zero, " quotient:", sp.factor(q.as_expr()))
# diagonal polynomial: g2^2+g3^2-1 numerator
dnum = sp.factor(sp.together(g2**2 + g3**2 - 1))
print("g2^2+g3^2-1 =", dnum)
print("time %.0fs" % (time.time() - T0))
