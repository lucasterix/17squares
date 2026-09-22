from fractions import Fraction as F
import mpmath as mp
mp.mp.dps=60

# ---------- exact rational chain for Corollary 1/64 ----------
x = F(1,64)
lb = 1 - x - x*x/2 - x**3/6          # <= ell(1/64) by cos>=1-x^2/2, sin>=x-x^3/6, sin2x<=2x
print("Taylor lower bound for ell(1/64) =", lb, "==1548095/1572864 ?", lb==F(1548095,1572864))
tgt = F(3937,4000)
print("lb - 3937/4000 =", lb-tgt, " == 451/196608000 ?", lb-tgt==F(451,196608000), " >0:", lb>tgt)

L0 = F(11689,2500)
print("L0 =", L0, "= 4.6756 ?", L0==F(46756,10000))
# need max(L0/5,(2L0-4-sqrt2)/4) < 3937/4000
print("L0/5 =", L0/5, "<3937/4000:", L0/5 < tgt)
# (2L0-4-sqrt2)/4 < 3937/4000  <=>  sqrt2 > 2L0-4-4*3937/4000
need = 2*L0-4-4*tgt
print("need sqrt2 >", need, "=", float(need))
r = F(7071,5000)
print("r=7071/5000, r^2 =", r*r, "<2:", r*r<2, "; r >= need:", r>=need, "; r>need:", r>need)
# strictness: sqrt2 > r >= need  -> need strict need<sqrt2. r*r<2 so r<sqrt2. r>=need gives sqrt2>need. ok
print("r - need =", r-need)
# 9/2 < L0 < 4+1/sqrt2  via 1/sqrt2 > 7071/10000
q=F(7071,10000); print("q^2 =", q*q, "< 1/2:", q*q<F(1,2))
print("9/2<L0:", F(9,2)<L0, " L0 < 4+7071/10000:", L0 < 4+q)

# ---------- high precision sanity ----------
def ell(t): return mp.cos(t)+mp.sin(t)-mp.sin(2*t)
d=mp.mpf(1)/64
print("\nell(1/64) =", ell(d))
thr = (2*mp.mpf(46756)/10000-4-mp.sqrt(2))/4
print("threshold (2L0-4-sqrt2)/4 =", thr)
print("L0/5 =", mp.mpf(46756)/10000/5)
print("margin ell(1/64)-thr =", ell(d)-thr)
# largest delta that works at L0
f=lambda t: ell(t)-thr
dmax=mp.findroot(f, 0.0156)
print("largest delta usable at L0 =", dmax, " rad =", dmax*180/mp.pi, "deg ; 1/64 =", d)
print("1/64 in degrees:", d*180/mp.pi)

# ---------- ell' identity and monotonicity, f_g min ----------
import sympy as sp
t,g,w=sp.symbols('t g w',positive=True)
ellS=sp.cos(t)+sp.sin(t)-sp.sin(2*t)
print("\nell' - (cos t - sin t)(1-2(cos t+sin t)) simplifies to:",
      sp.simplify(sp.diff(ellS,t)-(sp.cos(t)-sp.sin(t))*(1-2*(sp.cos(t)+sp.sin(t)))))
print("sin2t - ((cos t+sin t)^2-1) =", sp.simplify(sp.sin(2*t)-((sp.cos(t)+sp.sin(t))**2-1)))
print("w*ell as poly in w: w+w^2-w^3 ; 1-(w-1)^2(w+1) - (w+w^2-w^3) =",
      sp.expand(1-(w-1)**2*(w+1)-(w+w**2-w**3)))
import mpmath as mp, sympy as sp
from sympy import Rational as R, sqrt
mp.mp.dps=40
def ell(t): return mp.cos(t)+mp.sin(t)-mp.sin(2*t)
print("delta_max(L) = largest delta for which Thm 'robust' applies:")
for L in ['4.5','4.51186','4.55','4.6','4.65','4.6756','4.70710']:
    Lf=mp.mpf(L); thr=max(Lf/5,(2*Lf-4-mp.sqrt(2))/4)
    if thr>=1: print("   L=%s  threshold=%.8f >= ell(0)=1 -> theorem VACUOUS"%(L,thr)); continue
    dm=mp.findroot(lambda t: ell(t)-thr, 0.01)
    print("   L=%-8s threshold=%.9f  delta_max=%.8f rad = %.6f deg"%(L,thr,dm,dm*180/mp.pi))
print("   1/64 rad = %.6f deg ; delta_* (cap / tilt thm) = 5.3116153950133 deg"%(mp.mpf(1)/64*180/mp.pi))
print("   crossover of the two branches at L=(20+5 sqrt2)/6 =",(20+5*mp.sqrt(2))/6)
print("   theorem becomes vacuous (threshold>=1) at L =", (8+mp.sqrt(2))/2, " (=4+1/sqrt2) and L=5")

# exact witness that Prop 'budget's inner step fails at an edge-line
L=R(11689,2500); s=R(3937,4000); d=L-4*s; gam=L-4
xc=R(9,5); a=xc-s
print("\nEdge-line witness for Prop 'budget':  L=%s s=%s d=%s gamma=%s"%(L,s,d,gam))
print("  a = 9/5 - s =",a,"= %.6f  in I=(%.6f,%.6f): "%(float(a),float(d),float(s)), d<a<s)
print("  probe k=1 sits at x = a+s =",xc)
print("  A axis-parallel centre (13/10,2) spans x in [0.8,1.8], B centre (23/10,2) spans x in [1.8,2.8]")
print("  interiors separated by the line x=9/5  -> admissible;  c_A(9/5)=c_B(9/5)=1, sum=2")
print("  three selected axis-parallel squares at (9/5,1),(9/5,3),(9/5,4): cores contain x=9/5 since |9/5-9/5|=0 < s/2")
print("  true occupied vertical length at x=9/5 is 3*1 + 1 = 4 <= L = %.4f  (consistent)"%float(L))
print("  but sum_j c_j = 2  >  L - n_k = %s = %.4f   <-- the inner step of Prop budget FAILS"%(L-3,float(L-3)))
print("  ceiling term = ceil(2-gamma) = %d  > r"%int(sp.ceiling(2-gam)))
# container / disjointness checks for the 5-square gadget
sqs=[("A",R(13,10),R(2)),("B",R(23,10),R(2)),("S1",R(9,5),R(1)),("S2",R(9,5),R(3)),("S3",R(9,5),R(4))]
ok=True
for n,x,y in sqs:
    c=(x-R(1,2)>=0) and (x+R(1,2)<=L) and (y-R(1,2)>=0) and (y+R(1,2)<=L)
    ok&=c
    print("   %-3s centre (%s,%s) in container: %s"%(n,x,y,c))
for i in range(len(sqs)):
    for j in range(i+1,len(sqs)):
        n1,x1,y1=sqs[i]; n2,x2,y2=sqs[j]
        disj = abs(x1-x2)>=1 or abs(y1-y2)>=1
        ok&=disj
        if not disj: print("   OVERLAP",n1,n2)
print("   all five pairwise-disjoint and inside the container:",ok)
