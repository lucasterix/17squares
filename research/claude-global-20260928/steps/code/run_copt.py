import sys, time, pickle
import numpy as np
from copt import Sites, ChargeLP, grid_sites
L=float(sys.argv[1]); sp=float(sys.argv[2]); jit=float(sys.argv[3]); rounds=int(sys.argv[4]); nth=int(sys.argv[5])
tag=sys.argv[6] if len(sys.argv)>6 else 'run'
S=Sites(grid_sites(L,sp,jit),L)
lp=ChargeLP(L,S)
seen=set()
for i in range(len(S.xy)):
    lp.add_orbit((i,),1,(1,))
print('sites',len(S.xy),'point orbits',len(lp.orbits),flush=True)
rng=np.random.default_rng(0)
for _ in range(500):
    th=rng.uniform(0,np.pi/4); r=(np.cos(th)+np.sin(th))/2
    lp.add_placement((rng.uniform(r,L-r),rng.uniform(r,L-r),th))
thetas=np.linspace(0,np.pi/4,nth)
t0=time.time()
M=lp.optimize(thetas,rounds=rounds)
print('RESULT L',L,'sp',sp,'jit',jit,'M*',M,'orbits',len(lp.orbits),'time',time.time()-t0,flush=True)
pickle.dump({'L':L,'xy':S.xy,'orbits':[(ims,r.k,r.coeffs) for ims,r in lp.orbits],'w':lp.w,'P':lp.P,'mu':lp.mu},open(f'copt_{tag}.pkl','wb'))
