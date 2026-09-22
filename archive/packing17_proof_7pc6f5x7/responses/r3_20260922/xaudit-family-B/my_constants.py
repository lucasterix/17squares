"""xaudit-family-B: independent exact (Fraction) re-derivation of every constant used by family-B.
Nothing imported from family-B."""
from fractions import Fraction as F
from math import isqrt
V=F(11689,2500); s=F(3937,4000); d=V-4*s; g=V-4; D=s+d; h=s-d
print("V",V,"s",s,"d",d,float(d),"gamma",g,float(g),"D",D,float(D),"h",h,float(h))
assert d==F(3693,5000) and g==F(1689,2500) and D==F(34457,20000)
# bands
C=[(k*s+d,(k+1)*s) for k in range(4)]; B=[(i+g,F(i+1)) for i in range(4)]
for k in range(4): assert B[k][0] < C[k][0] and C[k][1] <= B[k][1], "C_k subset B_k"
print("C_k in B_k: OK;  k*s+d-(k+gamma) =",[ (k*s+d-(k+g)) for k in range(4)], "= (4-k)(1-s):",[ (4-k)*(1-s) for k in range(4)])
# sqrt2 bounds
q2=F(141421356,10**8); q2u=F(141421357,10**8); assert q2*q2<2<q2u*q2u
# gamma+d < sqrt2 ?  (gamma+d)^2 < 2
print("gamma+d =",g+d,float(g+d),"; (gamma+d)^2 <2:",(g+d)**2<2, "; sqrt2-(gamma+d) ~",2**0.5-float(g+d))
# f(w)=w-g(w^2-1) decreasing on [1,sqrt2]: f'=1-2gw<=1-2g<0
assert 2*g>1
def f(w): return w-g*(w*w-1)
# f_min = sqrt2-gamma > d ?  (sqrt2 > gamma+d) yes above. f_min > d margin
print("f_min lower bound q2-gamma =",q2-g,"; q2-gamma-d =",q2-g-d, float(q2-g-d))
# gamma/2 < s  (Lemma 1)
print("gamma/2 < s:", g/2 < s, float(g/2), float(s))
# Lemma 2 constant: V-2-2s and 2*7071^2 < 10^8
print("V-2-2s =",V-2-2*s, "; (V-2-2s)^2*2 <1 :", 2*(V-2-2*s)**2 < 1, "; 2*7071^2 =",2*7071**2)
# Lemma 2 auxiliary identities
for r in (1,2):
    assert (r+1)*s+d-1-(r+g) == (3-r)*(1-s) and (3-r)*(1-s)>0
    assert (r+1)*s+d-(r+2) == (r+1)*(s-1)+d-1 and (r+1)*(s-1)+d-1<0
print("Lemma 2 window identities: OK for r,k in {1,2}")
# gamma*c<1 for c<=1: gamma<1 ok. X <= gamma*sigma*c <= gamma/2 ; gamma/2 vs h=s-d:
print("gamma/2 =",float(g/2)," h=s-d =",float(h)," gamma/2 - h =",float(g/2-h)," < d:",g/2-h<d)
# corollary constants
W1=F(1041,1000); W2=F(6311,5000)
A=f(W1)+q2-g-D; Bm=2*f(W2)-D
print("A: f(W1)+q2-gamma-D =",A,float(A),"claimed 571691/2500000000:",A==F(571691,2500000000))
print("B: 2f(W2)-D =",Bm,float(Bm),"claimed 2727731/31250000000:",Bm==F(2727731,31250000000))
print("W2 > 121/100:",W2>F(121,100))
# cor:thirteen constants (upstream) for consistency
W=F(121,100); f0=W-g*(W*W-1); print("2f0-D =",2*f0-D, "; 1/W-(D-f0) =",1/W-(D-f0))
# UMAX / U45 checks
UMAX=F(41422,10**5); U45=F(41421,10**5)
assert 2*UMAX/(1-UMAX**2)>1 and 2*U45/(1-U45**2)<1
print("UMAX ok; theta(UMAX)-pi/4 (eye):", 2*__import__('math').atan(float(UMAX))-__import__('math').pi/4)
# Lipschitz of W(x)=|cos x|+|sin x| : |W'| = |cos x - sin x| <= 1 on (0,pi/2)  -> 1-Lipschitz; family-B uses 3/2 (conservative)
import math
print("max |W'| sampled (eye):", max(abs(math.cos(x)-math.sin(x)) for x in [i*1e-4 for i in range(0,15708)]))
