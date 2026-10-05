import numpy as np, sys, time
from sweep import FeatureSystem, min_charge
rng=np.random.default_rng(3)
L=4.6
xy=rng.uniform(0,L,(400,2))
fs=FeatureSystem(xy)
for i in range(len(xy)): fs.add_image((i,),1,(1,),i)
for t in range(200):
    i=rng.integers(400); d=np.hypot(*(xy-xy[i]).T); nb=np.argsort(d)[1:6]; j,k=rng.choice(nb,2,replace=False)
    fs.add_image((int(i),int(j),int(k)),2,(1,1,1),400+t)
print('built', len(fs.imgs), flush=True)
w={f:rng.uniform(0,1) for f in range(600)}
b=0.4999
th=0.2
r=0.5*(np.cos(th)+np.sin(th))
u0,u1,v0,v1,ww=fs.boxes(th,b,w)
print('boxes',len(u0), (u0>u1).sum(), (v0>v1).sum(), flush=True)
val,p=min_charge(fs,w,L,th,b,r)
print(val,p,flush=True)
