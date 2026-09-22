import numpy as np, itertools, pickle, sys, scipy.linalg as sla
from scipy.optimize import linprog
from cons2 import *
from opt import loadz, admissibility, bestbranchmap, minimizeL
z0,U=loadz(); EPS=1e-11
# rebuild contact / branch structure directly with typed constraints
def branchG(z,o,m,q): return min(gval(z,('P',o,m,q,k)) for k in range(4))
wallact=[]
for q in range(17):
    for w in ['x>=0','y>=0','x<=L','y<=L']:
        vals=[gval(z0,('W',q,w,k)) for k in range(4)]
        if abs(min(vals))<EPS: wallact+= [('W',q,w,k) for k in range(4) if abs(vals[k])<EPS]
contacts={}
for i,j in itertools.combinations(range(17),2):
    tb=[];best=-9
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=branchG(z0,o,m,q); best=max(best,G)
            if abs(G)<EPS: tb.append((o,m,q))
    if best<EPS: contacts[(i,j)]=tb
pairs=sorted(contacts)
def build(combo):
    cons=list(wallact)
    for p,ci in zip(pairs,combo):
        o,m,q=contacts[p][ci]
        cons+=[('P',o,m,q,k) for k in range(4) if abs(gval(z0,('P',o,m,q,k)))<EPS]
    return cons
def analyse(combo):
    cons=build(combo); A=np.array([ggrad(z0,c) for c in cons]); m=len(A)
    nvar=2*m; cc=np.zeros(nvar); cc[m:]=-1
    Aeq=np.zeros((52,nvar)); Aeq[:,:m]=A.T; beq=np.zeros(52); beq[51]=1
    Aub=np.zeros((m,nvar))
    for i in range(m): Aub[i,m+i]=1; Aub[i,i]=-1
    r=linprog(cc,A_ub=Aub,b_ub=np.zeros(m),A_eq=Aeq,b_eq=beq,bounds=[(0,None)]*m+[(0,1)]*m,method='highs')
    lam=r.x[:m]; S=[i for i in range(m) if lam[i]>1e-9]; Nn=[i for i in range(m) if i not in S]
    Hl=sum(lam[k]*ghess(z0,cons[k]) for k in range(m) if lam[k]>0)
    Z=sla.null_space(A[S],rcond=1e-10)
    return cons,A,lam,S,Nn,Z,Z.T@Hl@Z,A[Nn]@Z
combo=(1,0,0,0,0,1,0,0,1,0,0,0,0,0,2,0,0,0,0,0,0,2)
cons,A,lam,S,Nn,Z,Q,M=analyse(combo)
print("combo",combo,"6-9 branch",contacts[(6,9)][combo[14]],"|S|=%d kerdim=%d"%(len(S),Z.shape[1]))
w,v=np.linalg.eigh(Q); print("eigs Q:",np.array2string(w,precision=6))
# search cone for max Q
rng=np.random.default_rng(3); best=(-9,None)
for t in range(20000):
    y=rng.normal(size=Z.shape[1])
    for _ in range(200):
        s=M@y; bad=np.where(s<-1e-13)[0]
        if not len(bad): break
        r2=bad[np.argmin(s[bad])]; nr=M[r2]; y=y-(nr@y)/(nr@nr)*nr
    n=np.linalg.norm(y)
    if n<1e-9 or (M@y).min()<-1e-9: continue
    y/=n; val=y@Q@y
    if val>best[0]: best=(val,y.copy())
print("max Q found on cone: %.8f"%best[0])
dd=Z@best[1]
print("direction:",[(i,round(dd[3*i],5),round(dd[3*i+1],5),round(dd[3*i+2],5)) for i in range(17) if max(abs(dd[3*i:3*i+3]))>1e-7])
print("unstressed slacks along d:",np.array2string(M@best[1],precision=6))
# Newton continuation on {g_S = 0, (z-z0).d = s}
def cont(dvec,s):
    z=z0+s*dvec
    for it in range(80):
        F=np.array([gval(z,cons[k]) for k in S]+[ (z-z0)@dvec - s ])
        Jm=np.array([ggrad(z,cons[k]) for k in S]+[dvec])
        dz=np.linalg.lstsq(Jm,-F,rcond=None)[0]
        z=z+dz
        if np.linalg.norm(F)<1e-14: break
    return z,np.linalg.norm(F)
print()
print("   s      L(s)-U          predicted -Q/2 s^2     min unstressed slack   true wall/pair margin")
for s in [3e-3,1e-2,3e-2,1e-1]:
    for sg in (1,-1):
        z,res=cont(dd,sg*s)
        pred=-0.5*best[0]*s*s
        ms=min(gval(z,cons[k]) for k in Nn)
        wm,pm=admissibility(z)
        print("%+8.4f  %+.6e   %+.6e   %+.3e   %+.2e %+.2e  (newton res %.1e)"%(sg*s,z[51]-U,pred,ms,wm,pm,res))
