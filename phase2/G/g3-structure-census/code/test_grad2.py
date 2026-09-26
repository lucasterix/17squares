import numpy as np, math
from core_g3 import efg3
from engine_g3 import Ctx
rng=np.random.default_rng(5); n=17
for trial in range(4):
    X=np.concatenate([rng.uniform(0.3,4.4,n),rng.uniform(0.3,4.4,n),rng.uniform(-1,1,n),[4.6]])
    X[3]=2.3+0.1*trial; X[n+3]=2.25   # a square covering the centre point
    c=Ctx(n); c.cp[:]=1; c.cptau=0.2 if trial%2 else 0.9; c.cpr=0.3
    c.nearw[5,trial%4]=1; c.nearw[6,(trial+1)%4]=1; c.neardel=0.1
    c.dj[7]=1; c.djtau[7]=0.3; c.djdel[7]=0.5; c.djw[7,0]=1
    c.cemp[1]=1; c.crad=0.7; c.cen[9]=1; c.crho=0.3
    G=np.empty(3*n+1)
    for withL in (0,1):
        f=efg3(X,n,4.6,withL,10.0,G,*c.args()); Gn=np.zeros_like(G); h=1e-7
        for q in range(3*n+withL):
            Xp=X.copy();Xp[q]+=h;Xm=X.copy();Xm[q]-=h; G2=np.empty_like(G)
            Gn[q]=(efg3(Xp,n,4.6,withL,10.0,G2,*c.args())-efg3(Xm,n,4.6,withL,10.0,G2,*c.args()))/(2*h)
        print(trial,withL,'f=%.3f maxerr %.2e'%(f,np.abs(G[:3*n+withL]-Gn[:3*n+withL]).max()))
