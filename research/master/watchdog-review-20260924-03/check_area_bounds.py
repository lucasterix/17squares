"""Exact rational inequalities used in M1X_SCOPE.md; no sampled inference."""
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Do not use -O")
V, s = F(11689,2500), F(3937,4000)
d=V-4*s
m=F(13,250)
c, a=(1-m*m)/(1+m*m), 2*m/(1+m*m)
w=c+a
ell0, ell=s+d-1, s+d-w
lam=1/c
assert c*c+a*a==1 and 0<a<c and 0<d<s and 5*s>V
assert w==F(68831,62669)
assert 0<ell0<2*s-1 and 0<ell<2*s-lam and ell<2*s-w
assert s<lam<2*s and s<w<2*s
assert s-1/(2*w)<w/2 and s+d-w/2<d+1/(2*w)
assert s-F(1,2)<F(1,2) and s+d-F(1,2)<d+F(1,2)
assert s+d<V
g=s+d/2
assert 2*d*d>1 and 2*s*s>1
assert 2*g*g>1 and 2*(V-g)*(V-g)>1
alpha0=1+(1-s)/ell0
alpha=1+(lam-s)/ell
beta=1+(w-s)/ell
for n in range(17):
    mixed=(16-n)*alpha0+n*alpha+2
    double=(16-n)*alpha0*alpha0+n*alpha*beta+2
    assert mixed<=20 and double<=25
    assert mixed<F(18543,1000) and double<F(21565,1000)
print("M1X exact prerequisites and all 17 affine bounds PASS")
for k,v in [('alpha0',alpha0),('alpha',alpha),('beta',beta)]:
    print(k,'=',v)
print("The averaging argument is analytic, not a finite experiment.")
