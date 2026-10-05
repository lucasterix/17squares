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
w={f:rng.uniform(0,1) for f in range(600)}
b=0.4999
W=np.array([w[i] for i in range(400)])
for th in [0.0,0.2,0.5,0.7]:
    r=0.5*(np.cos(th)+np.sin(th))
    t0=time.time(); val,p=min_charge(fs,w,L,th,b,r); t1=time.time()
    c,s=np.cos(th),np.sin(th)
    U=c*xy[:,0]+s*xy[:,1]; V=-s*xy[:,0]+c*xy[:,1]
    def charge(x,y):
        cu=c*x+s*y; cv=-s*x+c*y
        capp=(np.abs(U-cu)<=b)&(np.abs(V-cv)<=b)
        return capp[:400]@W+sum(w[f]*(capp[list(sites)].sum()>=2) for (sites,terms),f in zip(fs.imgs[400:],fs.fid[400:]))
    best=1e9
    for _ in range(20):
        N=20000
        X=rng.uniform(r,L-r,N); Y=rng.uniform(r,L-r,N)
        CU=c*X+s*Y; CV=-s*X+c*Y
        cap=(np.abs(U[None,:]-CU[:,None])<=b)&(np.abs(V[None,:]-CV[:,None])<=b)
        ch=cap[:, :400]@W
        for (sites,terms),f in zip(fs.imgs[400:],fs.fid[400:]):
            ch+= w[f]*(cap[:,list(sites)].sum(1)>=2)
        best=min(best,ch.min())
    print('th',th,'sweep',round(val,5),'at argmin',round(charge(p[0],p[1]),5),'sample min',round(best,5),'t',round(t1-t0,3),flush=True)
