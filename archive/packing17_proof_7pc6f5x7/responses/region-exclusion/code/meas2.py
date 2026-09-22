import numpy as np
from mpmath import mp, mpf, findroot, cos, sin
mp.dps=80
def G(t,r):
    a = 1 - (r-cos(t))*cos(t)/sin(t); return a*a + cos(t)**2 - r*r
def dG(t,r,h=mpf(10)**-35): return (G(t+h,r)-G(t-h,r))/(2*h)
t,r=findroot(lambda t,r:[G(t,r),dG(t,r)],(mpf('1.27318'),mpf('0.8729246')))
C=[121002681550,130050390498,-26800729830,-186818851683,-154724420576]
val=sum(mpf(C[k])*r**k for k in range(5))
print("rho_2   =",mp.nstr(r,50)); print("P(rho_2)=",mp.nstr(val,8))

def segdist(P,Q):
    d=Q-P; L2=(d*d).sum(-1); s=np.clip(-((P*d).sum(-1))/np.maximum(L2,1e-300),0,1)
    pt=P+s[...,None]*d; return np.hypot(pt[...,0],pt[...,1])
def dist_grid(a,b,t):
    Cc,S=np.cos(t),np.sin(t)
    V=[np.stack([a,b+Cc],-1),np.stack([a+S,b],-1),np.stack([a+S+Cc,b+S],-1),np.stack([a+Cc,b+Cc+S],-1)]
    return np.min(np.stack([segdist(V[k],V[(k+1)%4]) for k in range(4)],0),0)
for L in (4.5625,4.60,4.6755):
  for RC in (0.85,0.872924607):
    K=600;N=500; tot=0.0; hit=0.0
    g=(np.arange(N)+0.5)*RC/N; A,B=np.meshgrid(g,g,indexing='ij')
    for t in (np.arange(K)+0.5)*(np.pi/2)/K:
        w=np.cos(t)+np.sin(t); tot+=(L-w)**2
        hit+=(dist_grid(A,B,t)<=RC).mean()*RC*RC
    tot*=(np.pi/2)/K; hit*=(np.pi/2)/K; p=hit/tot
    q=1-(1-p)**17-17*p*(1-p)**16
    rng=np.random.default_rng(0); n=400000
    U=rng.random((n,17,4))<p
    u4=float(((U.sum(axis=1)>=2).any(axis=1)).mean())
    print(f"L={L}: RC={RC}: total meas={tot:.4f} corner meas={hit:.4f} p={p:.5f} "
          f"excl(1 corner)={q:.4f} excl(4 corners)={u4:.4f}")
