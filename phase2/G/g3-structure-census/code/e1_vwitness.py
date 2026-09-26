"""FLOAT witnesses at L < V from E1: (a) a corner vacated (no square within Chebyshev distance delta),
(b) E1's rattler tilted by >= t deg.  Energy minimisation at fixed container side (core_g3 class terms)."""
import json, math, numpy as np
from engine_g3 import Ctx, minimize_E, container_feasible, tilts_deg
from run_g3 import d4, in_class
from core_s6 import normalize
WS='/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U=4.675530093604551; V=11689/2500; N=17
recs=[json.loads(l) for l in open(WS+'/phase1/C/catalogue.jsonl')]
E=[r for r in recs if abs(r['L']-U)<1e-9]
out=open('../runs/vwitness.jsonl','w')
rng=np.random.default_rng(11)
Lt=V-3e-6
def attempt(X,ctx,cls,P,reps=40,noise=0.004):
    for k in range(reps):
        Y=X.copy()
        if k: Y[:2*N]+=rng.normal(0,noise,2*N)
        if minimize_E(Y,ctx,Lt,maxiter=30000)<=1e-20 and container_feasible(Y,Lt,tol=1e-10) and in_class(cls,P,Y,Lt):
            return Y
    return None
done_c=done_b=False
for r in E[:12]:
    X0,L0=normalize(np.array(r['X']),N); X=X0.copy(); X[:2*N]*=Lt/L0
    if not done_c:
        for g in range(4):
            Xg=d4(X,Lt,g)
            for dl in (0.105,0.1):
                c=Ctx(N)
                for i in range(N):
                    c.dj[i]=1; c.djtau[i]=math.radians(46); c.djdel[i]=dl+2e-4; c.djw[i,0]=1; c.djw[i,2]=1
                Y=attempt(Xg,c,'corner',[45.0,dl])
                if Y is not None:
                    out.write(json.dumps(dict(cls='corner',P=[45.0,dl],L=Lt,X=[float(v) for v in Y],spec='vwit_corner',src=r['basin'],d4=g))+'\n'); out.flush()
                    print('corner vacated by %.3f at L=V-3e-6 (seed %s, g=%d)'%(dl,r['basin'][:30],g)); done_c=True; break
            if done_c: break
    if not done_b:
        tau=tilts_deg(X)
        for t in (7.4,7.2,7.0,6.5):
            for i in np.where(tau<6)[0]:
                c=Ctx(N); c.tge[i]=math.radians(t+0.02); c.tle[i]=math.radians(30)
                Y0=X.copy(); Y0[2*N+i]+=math.radians(t+0.1)
                Y=attempt(Y0,c,'band',[t,30.0,1],reps=6,noise=0.002)
                if Y is None:
                    Y0=X.copy(); Y0[2*N+i]-=math.radians(t+0.1)
                    Y=attempt(Y0,c,'band',[t,30.0,1],reps=6,noise=0.002)
                if Y is not None:
                    out.write(json.dumps(dict(cls='band',P=[t,30.0,1],L=Lt,X=[float(v) for v in Y],spec='vwit_band',src=r['basin'],sq=int(i)))+'\n'); out.flush()
                    print('square %d tilted to >= %.2f deg at L=V-3e-6 (seed %s)'%(i,t,r['basin'][:30])); done_b=True; break
            if done_b: break
    if done_c and done_b: break
