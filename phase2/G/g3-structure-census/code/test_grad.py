import numpy as np, math
from core_g3 import efg3
from engine_g3 import Ctx
rng=np.random.default_rng(1)
n=17
for trial in range(6):
    X=np.concatenate([rng.uniform(0.3,4.4,n),rng.uniform(0.3,4.4,n),rng.uniform(-1,1,n),[4.6]])
    c=Ctx(n)
    c.tle[:5]=0.1; c.tge[5:9]=0.3; c.tle[5:9]=0.5
    for i in range(9,17):
        c.dj[i]=1; c.djtau[i]=0.2; c.djdel[i]=0.4; c.djw[i,trial%4]=1; c.djw[i,(trial+1)%4]=1; c.djmode[i]=trial%2
    c.cemp[trial%4]=1; c.crad=0.9
    G=np.empty(3*n+1)
    for withL in (0,1):
        f=efg3(X,n,4.6,withL,10.0,G,*c.args())
        Gn=np.zeros_like(G); h=1e-7
        for q in range(3*n+withL):
            Xp=X.copy();Xp[q]+=h;Xm=X.copy();Xm[q]-=h
            G2=np.empty_like(G)
            Gn[q]=(efg3(Xp,n,4.6,withL,10.0,G2,*c.args())-efg3(Xm,n,4.6,withL,10.0,G2,*c.args()))/(2*h)
        err=np.abs(G[:3*n+withL]-Gn[:3*n+withL]).max()
        print(trial,withL,'f=%.4f'%f,'maxerr %.2e'%err, 'scale %.2e'%np.abs(Gn).max())
