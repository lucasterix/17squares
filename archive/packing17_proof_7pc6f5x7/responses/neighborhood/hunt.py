import numpy as np, itertools, sys, json
from opt import *
z0,U=loadz()
print("U=%.20f"%U); sys.stdout.flush()
rng=np.random.default_rng(12345)
best=(1e9,None)
rows=[]
for trial in range(4000):
    scale=10**rng.uniform(-3.2,-1.0)
    z=z0.copy()
    z[:51]+=rng.normal(size=51)*scale
    z[51]+=abs(rng.normal())*scale*2
    bm=bestbranchmap(z)
    r=minimizeL(z,bm,maxiter=400)
    pass
    zz=r.x if r.x is not None else z
    wm,pm=admissibility(zz)
    if wm>-1e-11 and pm>-1e-11:
        rows.append((zz[51],wm,pm))
        if zz[51]<best[0]: best=(zz[51],zz.copy()); print("  new best L=%.18f  (U-L=%.3e) margins %.2e %.2e"%(zz[51],U-zz[51],wm,pm)); sys.stdout.flush()
    if (trial+1)%250==0:
        print("trial",trial+1,"admissible found",len(rows),"best L=%.18f"%best[0]); sys.stdout.flush()
print("=== DONE ===  best L = %.20f ; U = %.20f ; U-L = %.3e"%(best[0],U,U-best[0]))
np.save('hunt_best.npy',best[1])
