"""EXACT (sympy, rational arithmetic) verification that E1 satisfies the reduced pocket system:
(1) chain: f(c,s) = (t+1)(t+5)/(1+2t-t^2) identically in t;
(2) W1(t0,w0) = W2(t0,w0) = 0 in K = Q[t]/(PT) with w0 = W_NUM(t0)/W_DEN;
(3) the resultant Res_w(N1,N2) is divisible by PT (pocket system closes exactly at E1's field);
(4) the reduced-model obstacle data (Yq, Xr, P3, P8, P0) agree with E1's exact coordinates in K.
Exit code 0 iff all checks pass."""
import sys, sympy as sp
from e1exact import PT, W_NUM, W_DEN
t, w = sp.symbols('t w')
half = sp.Rational(1, 2)
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
cp = (1 - w**2)/(1 + w**2); spp = 2*w/(1 + w**2)
L = (3 + 2*c + 3*s)/(c + s)
ok = True
chk = sp.simplify(L - (t + 1)*(t + 5)/(1 + 2*t - t**2))
print("(1) f - (t+1)(t+5)/(1+2t-t^2) =", chk); ok &= (chk == 0)
P3 = -s*(L - 2) + c + sp.Rational(3, 2)
P8 = -s*(L - 1) + 2*c + sp.Rational(3, 2)
P0 = -s*L + 2*c + (c + s)**2/2 + 1
Yq = 1 + (P3 + half + s)/c
Xr = (c*(L - 1) - P0 - half)/s - 1
alo = cp + spp*Yq + half
ahi = cp*Xr + spp*(L - 1) - half
bhi = -spp + cp*(L - 1) - half
sig = spp*c - cp*s; kap = cp*c + spp*s
W1 = sp.together(ahi - alo)
W2 = sp.together(sig*(alo + half) + kap*(bhi - half) - P8 - half)
N1, D1 = sp.fraction(sp.factor(W1)); N2, D2 = sp.fraction(sp.factor(W2))
N1 = sp.Poly(sp.expand(N1), t, w); N2 = sp.Poly(sp.expand(N2), t, w)
print("deg N1 (t,w):", N1.degree(t), N1.degree(w), " deg N2:", N2.degree(t), N2.degree(w))
PTp = sp.Poly(PT, t)
w0 = sp.Poly(W_NUM, t)*sp.Rational(1, W_DEN)
def reduce_at_w0(N):
    # substitute w = w0(t) and reduce modulo PT
    expr = sp.Poly(0, t)
    Nd = N.as_dict()
    wpow = {0: sp.Poly(1, t)}
    maxw = max(k[1] for k in Nd)
    for k in range(1, maxw + 1):
        wpow[k] = (wpow[k-1]*w0).rem(PTp)
    for (i, j), a in Nd.items():
        expr += (sp.Poly(t**i, t)*wpow[j]*a).rem(PTp)
    return expr.rem(PTp)
r1 = reduce_at_w0(N1); r2 = reduce_at_w0(N2)
print("(2) N1(t0,w0) mod PT =", r1.as_expr(), " N2(t0,w0) mod PT =", r2.as_expr())
ok &= r1.is_zero and r2.is_zero
# denominators nonzero at E1 (checked numerically with 60 digits: they are products of (1+t^2),(1+w^2),c,s,(1+2t-t^2))
import mpmath as mp
mp.mp.dps = 60
from e1exact import hor
t0 = mp.findroot(lambda x: hor(PT, x), mp.mpf('0.46838145952353194'))
w0v = hor(W_NUM, t0)/W_DEN
for nm, D in (("D1", D1), ("D2", D2)):
    val = sp.lambdify((t, w), D, 'mpmath')(t0, w0v)
    print("   ", nm, "at E1 =", mp.nstr(val, 8)); ok &= abs(val) > 1e-10
R = sp.resultant(N1.as_expr(), N2.as_expr(), w)
R = sp.Poly(R, t)
q, rem = R.div(PTp)
print("(3) deg Res_w(N1,N2) =", R.degree(), "; Res mod PT =", rem.as_expr() if rem.is_zero else "NONZERO")
ok &= rem.is_zero
fac = sp.factor_list(R.as_expr())
print("    factor degrees of Res:", sorted([(sp.Poly(f, t).degree(), m) for f, m in fac[1]]))
# (4) E1 exact coordinates vs model (as rational functions of t, the E1 closed forms from e1.py)
T = t*t + 1; D = t*t - 2*t - 1
def P(desc): return sum(a*t**(len(desc)-1-i) for i, a in enumerate(desc))
x3 = P([1,-12,-9,0,-13,-4,-3])/(2*T**2*D); y3 = -P([1,12,-9,16,11,4,5])/(2*T**2*D)
x8 = -P([1,4,7,24,11,4,5])/(2*T**2*D); y8 = P([1,-8,-13,-16,-5,-8,-7])/(2*T**2*D)
x0 = -P([3,0,-8,56,30,32,16,8,7])/(2*T**3*D); y0 = P([1,4,-36,-36,-18,-20,-20,-12,-7])/(2*T**3*D)
y15 = -P([1,14,6,-6,-7])/(2*(t-1)*(t+1)*D); x10 = P([2,7,2,3])/(2*T)
checks = {
 "u3 chain": c*x3 + s*y3 - (c + 2*s + half),
 "u8 chain": c*x8 + s*y8 - (c + 2*s + half + 1),
 "u0 chain": c*x0 + s*y0 - (c + 2*s + half + 2),
 "p3=P3": -s*x3 + c*y3 - P3, "p8=P8": -s*x8 + c*y8 - P8, "p0=P0": -s*x0 + c*y0 - P0,
 "y15+1/2=Yq": y15 + half - Yq, "x10-1/2=Xr": x10 - half - Xr}
for k, e in checks.items():
    z = sp.simplify(e)
    print("(4)", k, "identically zero in t:", z == 0)
    ok &= (z == 0)
# (5) closed forms of the two gaps used by the checker: column gap g2 = L-1-Yq, top gap g3 = Xr-1
z2 = sp.simplify(L - 1 - Yq - 2*t**2/(1 - t**2)); z3 = sp.simplify(Xr - 1 - t*(t + 1)**2/(t**2 + 1))
print("(5) g2 = 2t^2/(1-t^2):", z2 == 0, "  g3 = t(t+1)^2/(t^2+1):", z3 == 0)
ok &= (z2 == 0) and (z3 == 0)
print("ALL EXACT CHECKS PASS" if ok else "FAILURE")
sys.exit(0 if ok else 1)
