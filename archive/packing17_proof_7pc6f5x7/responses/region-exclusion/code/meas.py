import numpy as np
from mpmath import mp, mpf, polyval, findroot
mp.dps=80
# --- verify the PSLQ minimal polynomial of rho_2 at higher precision -------------------------
from mpmath import cos,sin,sqrt,pi
def G(t,r):
    a = 1 - (r-cos(t))*cos(t)/sin(t)
    return a*a + cos(t)**2 - r*r
def dGdt(t,r,h=mpf(10)**-35):
    return (G(t+h,r)-G(t-h,r))/(2*h)
t,r=findroot(lambda t,r:[G(t,r),dGdt(t,r)],(mpf('1.27318'),mpf('0.8729246')))
C=[121002681550, 130050390498, -26800729830, -186818851683, -154724420576]
val=sum(mpf(C[k])*r**k for k in range(5))
print("rho_2 =",mp.nstr(r,50))
print("P(rho_2) =",mp.nstr(val,10), "  |P|/max|coef| =",mp.nstr(abs(val)/max(abs(c) for c in C),5))
# --- placement measures ---------------------------------------------------------------------
L=4.6755; RC=0.85
def dist0(a,b,t):
    ct,st=np.cos(t),np.sin(t)
    Lf=np.array([a,b+ct]); B=np.array([a+st,b]); e=np.array([ct,st])
    V=np.array([Lf,B,B+e,Lf+e]); best=1e18
    for k in range(4):
        P,Q=V[k],V[(k+1)%4]; d=Q-P; s=np.clip(-(P@d)/(d@d),0,1); pt=P+s*d
        best=min(best,float(np.hypot(*pt)))
    return best
K=400; N=420
tot=0.0; hit=0.0
for t in (np.arange(K)+0.5)*(np.pi/2)/K:
    w=np.cos(t)+np.sin(t); side=L-w
    tot+=side*side
    # placements meeting D(0,RC): need wall gaps a,b <= RC
    g=(np.arange(N)+0.5)*RC/N
    A,Bv=np.meshgrid(g,g,indexing='ij')
    d=np.array([[dist0(a,b,t) for b in g] for a in g])
    hit+=(d<=RC).mean()*RC*RC
tot*= (np.pi/2)/K; hit*=(np.pi/2)/K
p=hit/tot
print(f"L={L}: total placement measure={tot:.5f}, corner-disc(r={RC}) measure={hit:.5f}, p={p:.6f}")
q=1-(1-p)**17-17*p*(1-p)**16
print(f"fraction of the 17-square configuration domain X_L excluded by ONE corner = {q:.6f}")
# union over 4 corners by Monte Carlo on the product measure (independent coordinates)
rng=np.random.default_rng(0); n=200000
cnt=0
for _ in range(20):
    U=rng.random((n//20,17,4))<p      # membership in each of the 4 corner sets (approx independent)
    cnt+=int(((U.sum(axis=1)>=2).any(axis=1)).sum())
print(f"fraction excluded by the FOUR corners together (independence model) = {cnt/n:.6f}")
