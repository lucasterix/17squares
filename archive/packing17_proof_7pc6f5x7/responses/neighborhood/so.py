import numpy as np, itertools, pickle, sys, scipy.linalg as sla
from scipy.optimize import linprog
from cons2 import *
from opt import loadz, admissibility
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
GR={}; HS={}
def build(combo):
    cons=list(wallact)
    for p,ci in zip(pairs,combo):
        o,m,q=contacts[p][ci]
        cons+=[('P',o,m,q,k) for k in range(4) if abs(gval(z0,('P',o,m,q,k)))<EPS]
    return cons
def G(c):
    if c not in GR: GR[c]=ggrad(z0,c)
    return GR[c]
def Hh(c):
    if c not in HS: HS[c]=ghess(z0,c)
    return HS[c]
def secondorder(cons, d, tol=1e-9):
    """min w_L s.t. grad g_k . w >= -d^T Hess g_k d for all k with grad g_k . d ~ 0"""
    K=[c for c in cons if abs(G(c)@d)<tol]
    A=np.array([G(c) for c in cons if abs(G(c)@d)<tol])
    b=np.array([-(d@Hh(c)@d) for c in cons if abs(G(c)@d)<tol])
    cobj=np.zeros(52); cobj[51]=1.0
    r=linprog(cobj,A_ub=-A,b_ub=b,bounds=[(-1e4,1e4)]*52,method='highs')
    return r, len(K)
combo=(1,0,0,0,0,1,0,0,1,0,0,0,0,0,2,0,0,0,0,0,0,2)
cons=build(combo)
import glob
# rebuild the escape direction exactly as in esc4
A=np.array([G(c) for c in cons]); m=len(A)
nvar=2*m; cc=np.zeros(nvar); cc[m:]=-1
Aeq=np.zeros((52,nvar)); Aeq[:,:m]=A.T; beq=np.zeros(52); beq[51]=1
Aub=np.zeros((m,nvar))
for i in range(m): Aub[i,m+i]=1; Aub[i,i]=-1
r=linprog(cc,A_ub=Aub,b_ub=np.zeros(m),A_eq=Aeq,b_eq=beq,bounds=[(0,None)]*m+[(0,1)]*m,method='highs')
lam=r.x[:m]; S=[i for i in range(m) if lam[i]>1e-9]; Nn=[i for i in range(m) if i not in S]
Hl=sum(lam[k]*Hh(cons[k]) for k in range(m) if lam[k]>0)
Z=sla.null_space(A[S],rcond=1e-10); Q=Z.T@Hl@Z; M=A[Nn]@Z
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
d=Z@best[1]
print("escape direction d: d^T H_lambda d = %.8f, d_L = %.2e"%(best[0],d[51]))
res,nK=secondorder(cons,d)
print("SECOND-ORDER LP along d: |K(d)| = %d, min w_L = %.10e, status %s"%(nK,res.fun,res.status))
print("  => second-order escape exists?" , res.fun< -1e-9)
print()
print("Now sweep the whole critical cone of this branch for a second-order escape:")
worst=(0,None)
rng=np.random.default_rng(11)
for t in range(3000):
    y=rng.normal(size=Z.shape[1])
    for _ in range(200):
        s=M@y; bad=np.where(s<-1e-13)[0]
        if not len(bad): break
        r2=bad[np.argmin(s[bad])]; nr=M[r2]; y=y-(nr@y)/(nr@nr)*nr
    n=np.linalg.norm(y)
    if n<1e-9 or (M@y).min()<-1e-9: continue
    y/=n; dd=Z@y
    rr,_=secondorder(cons,dd)
    if rr.status==0 and rr.fun<worst[0]: worst=(rr.fun,y.copy()); print("   new worst min w_L = %.6e (Q=%.5f)"%(rr.fun,y@Q@y)); sys.stdout.flush()
print("WORST min w_L over 3000 cone directions:",worst[0])
