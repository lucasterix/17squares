import sys, numpy as np
n=int(sys.argv[1]); L=float(sys.argv[2]); m=int(sys.argv[3]); out=sys.argv[4]
seed=int(sys.argv[5]) if len(sys.argv)>5 else 1
side=L-1.0
# valid start: solve the hard-core feasibility problem with a margin
from scipy.optimize import minimize as mz
def F(z, tgt):
    q=z.reshape(n,2); d=np.sqrt(((q[:,None,:]-q[None,:,:])**2).sum(-1)+np.eye(n)*9)
    return (np.maximum(tgt-d,0.0)**2).sum()
rng0=np.random.default_rng(7); p=None
for tgt in (1.06,):
    for _ in range(200):
        z0=rng0.random(2*n)*side
        r=mz(F,z0,args=(tgt,),method="L-BFGS-B",bounds=[(0,side)]*(2*n),
             options=dict(maxiter=20000,maxfun=200000,ftol=1e-20,gtol=1e-16))
        if r.fun<1e-18: p=r.x.reshape(n,2).copy(); break
    if p is not None: break
assert p is not None, "no valid hard-core start found"
d2=((p[:,None,:]-p[None,:,:])**2).sum(-1); iu=np.triu_indices(n,1)
dmin=np.sqrt(d2[iu].min())
print("start min distance = %.6f  (need >= 1)"%dmin)
assert dmin>=1.0
rng=np.random.default_rng(seed)
acc=0; tot=0; it=0; got=[]
burn=200000; gap=3000; step=0.22
while len(got)<m:
    it+=1
    i=rng.integers(n); old=p[i].copy()
    p[i]=old+rng.normal(0,step,2)
    ok=bool((p[i]>=0).all() and (p[i]<=side).all())
    if ok:
        d2=((p[i]-p)**2).sum(-1); d2[i]=9.0
        ok=bool((d2>=1.0).all())
    tot+=1
    if ok: acc+=1
    else: p[i]=old
    if it>burn and it%gap==0: got.append(p.copy()+0.5)
tau=rng.random((len(got),n))
with open(out,"w") as f:
    for cfg,tt in zip(got,tau):
        f.write(" ".join("%.17g"%float(v) for v in cfg[:,0])+" "+
                " ".join("%.17g"%float(v) for v in cfg[:,1])+" "+
                " ".join("%.17g"%float(v) for v in tt)+"\n")
print("samples %d acceptance %.3f"%(len(got),acc/tot))
# sanity: every sample must satisfy the hard-core + reduced-box conditions
bad=0
for cfg in got:
    if cfg.min()<0.5-1e-12 or cfg.max()>L-0.5+1e-12: bad+=1; continue
    d2=((cfg[:,None,:]-cfg[None,:,:])**2).sum(-1)
    if d2[np.triu_indices(n,1)].min()<1.0-1e-12: bad+=1
print("invalid samples:",bad)
