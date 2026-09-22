import numpy as np, itertools, pickle, sys
from scipy.optimize import linprog
from cons2 import *
from opt import loadz
z0,U=loadz(); EPS=1e-11
def branchG(z,o,m,q): return min(gval(z,('P',o,m,q,k)) for k in range(4))
wallact=[]
for q in range(17):
    for w in ['x>=0','y>=0','x<=L','y<=L']:
        vals=[gval(z0,('W',q,w,k)) for k in range(4)]
        if abs(min(vals))<EPS: wallact+=[('W',q,w,k) for k in range(4) if abs(vals[k])<EPS]
contacts={}
for i,j in itertools.combinations(range(17),2):
    tb=[];best=-9
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=branchG(z0,o,m,q); best=max(best,G)
            if abs(G)<EPS: tb.append((o,m,q))
    if best<EPS: contacts[(i,j)]=tb
pairs=sorted(contacts)
GR={}; HH={}
def gr(c):
    if c not in GR: GR[c]=ggrad(z0,c)
    return GR[c]
def hs(c):
    if c not in HH: HH[c]=ghess(z0,c)
    return HH[c]
def build(combo):
    cons=list(wallact)
    for p,ci in zip(pairs,combo):
        o,m,q=contacts[p][ci]
        cons+=[('P',o,m,q,k) for k in range(4) if abs(gval(z0,('P',o,m,q,k)))<EPS]
    return cons
NDIR=16
rng=np.random.default_rng(2024)
worstall=(1e9,None,None); nneg=0; done=0
for combo in itertools.product(*[range(len(contacts[p])) for p in pairs]):
    cons=build(combo); A=np.array([gr(c) for c in cons])
    A2=np.vstack([A,-np.eye(52)[51]])
    Hcache=[hs(c) for c in cons]
    for t in range(NDIR):
        obj=rng.normal(size=52)
        r=linprog(obj,A_ub=-A2,b_ub=np.zeros(len(A2)),bounds=[(-1,1)]*52,method='highs')
        if r.status!=0: continue
        d=r.x
        if np.linalg.norm(d)<1e-8: continue
        d=d/np.linalg.norm(d)
        sl=A@d
        K=[k for k in range(len(cons)) if abs(sl[k])<1e-9]
        if not K: continue
        AK=A[K]; bK=np.array([-(d@Hcache[k]@d) for k in K])
        c2=np.zeros(52); c2[51]=1.0
        rr=linprog(c2,A_ub=-AK,b_ub=bK,bounds=[(-1e5,1e5)]*52,method='highs')
        if rr.status!=0: continue
        if rr.fun<worstall[0]: worstall=(rr.fun,combo,d.copy())
        if rr.fun<-1e-7: nneg+=1
    done+=1
    if done%250==0:
        print(done,"selections; worst SO = %.6e ; negatives %d"%(worstall[0],nneg)); sys.stdout.flush()
print("=== SECOND-ORDER SWEEP DONE ===")
print("selections:",done,"  worst min w_L over all sampled cone directions: %.8e"%worstall[0])
print("negative cases:",nneg)
if worstall[1] is not None:
    print("worst combo:",worstall[1])
    d=worstall[2]
    print("dir:",[(i,round(d[3*i],5),round(d[3*i+1],5),round(d[3*i+2],5)) for i in range(17) if max(abs(d[3*i:3*i+3]))>1e-7],"dL",d[51])
    np.save('so2_worst.npy',d); pickle.dump(worstall[1],open('so2_worst_combo.pkl','wb'))
