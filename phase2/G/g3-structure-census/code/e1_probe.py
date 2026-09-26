"""FLOAT probes at fixed container side: how far can a corner of E1 be vacated, how far can E1's rattler tilt."""
import json, math, numpy as np, sys
from engine_g3 import Ctx, minimize_E, container_feasible, tilts_deg, wall_gaps
from run_g3 import d4, in_class
from core_s6 import normalize
WS='/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U=4.675530093604551; V=11689/2500; N=17
recs=[json.loads(l) for l in open(WS+'/phase1/C/catalogue.jsonl')]
E=[r for r in recs if abs(r['L']-U)<1e-9]
X0,L0=normalize(np.array(E[0]['X']),N)
rng=np.random.default_rng(0)
def try_class(X,L,ctx,cls,P,reps=30):
    best=None
    for k in range(reps):
        Y=X.copy()
        if k>0:
            Y[:2*N]+=rng.normal(0,0.01*(k%5+1)/5,2*N); Y[2*N:]+=rng.normal(0,0.01,N)
        f=minimize_E(Y,ctx,L,maxiter=20000)
        if f<=1e-20 and container_feasible(Y,L,tol=1e-10) and in_class(cls,P,Y,L):
            return Y
    return None
for Lt,name in ((U*(1+1e-9),'U'),(V,'V')):
    X=X0*1.0; X[:2*N]*=Lt/L0
    for g in (0,1,2,3):   # rotate so that each corner becomes SW
        Xg=d4(X,Lt,g)
        lo,hi=0.0,1.0
        for it in range(14):
            dl=0.5*(lo+hi)
            c=Ctx(N)
            for i in range(N):
                c.dj[i]=1; c.djtau[i]=math.radians(45.01); c.djdel[i]=dl; c.djw[i,0]=1; c.djw[i,2]=1
            Y=try_class(Xg,Lt,c,'corner',[45.01,dl],reps=12)
            if Y is None: hi=dl
            else: lo=dl
        print('L=%s corner g=%d: max vacancy (no square within cheb delta) in [%.4f, %.4f]'%(name,g,lo,hi),flush=True)
    # rattler / any single square max tilt
    tau=tilts_deg(X)
    best=(0,-1)
    for i in range(N):
        lo,hi=0.0,45.0
        for it in range(12):
            tt=0.5*(lo+hi)
            if tt<=tau[i]: lo=tt; continue
            c=Ctx(N); c.tge[i]=math.radians(tt)
            Y=X.copy(); Y[2*N+i]+=math.copysign(math.radians(tt-tau[i]), 1.0)
            ok=None
            for sgn in (1,-1):
                Y=X.copy(); Y[2*N+i]=X[2*N+i]+sgn*math.radians(tt-tau[i]+0.5)
                ok=try_class(Y,Lt,c,'band',[tt,45.0,1],reps=6)
                if ok is not None: break
            if ok is None: hi=tt
            else: lo=tt
        if lo>1.0: print('L=%s square %d (tilt %.2f, centre %.3f,%.3f): max tilt alone-ish in [%.2f,%.2f]'%(name,i,tau[i],X[i],X[N+i],lo,hi),flush=True)
