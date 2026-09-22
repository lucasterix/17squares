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
def build(combo):
    cons=list(wallact)
    for p,ci in zip(pairs,combo):
        o,m,q=contacts[p][ci]
        cons+=[('P',o,m,q,k) for k in range(4) if abs(gval(z0,('P',o,m,q,k)))<EPS]
    return cons
def maxrot(combo):
    cons=build(combo); A=np.array([ggrad(z0,c) for c in cons])
    # cone: A d>=0, dL<=0 (first-order rigidity forces dL=0), |d|_inf<=1
    A2=np.vstack([A, -np.eye(52)[51]])
    out={}
    for j in range(17):
        best=0.0
        for sg in (1,-1):
            c=np.zeros(52); c[3*j+2]=-sg
            r=linprog(c,A_ub=-A2,b_ub=np.zeros(len(A2)),bounds=[(-1,1)]*52,method='highs')
            if r.status==0: best=max(best,sg*r.x[3*j+2])
        out[j]=best
    return out
print("Max |d theta_j| over the TRUE first-order cone {grad g_k . d >=0 for genuine tight k, dL<=0, |d|_inf<=1}")
for name,combo in [("all-default", tuple([0]*22)),
                   ("6-9 -> (9,1,6)", (1,0,0,0,0,1,0,0,1,0,0,0,0,0,2,0,0,0,0,0,0,2))]:
    o=maxrot(combo)
    free=[(j,round(o[j],6)) for j in range(17) if o[j]>1e-7]
    print(" %-16s : squares with NONZERO rotation freedom -> %s"%(name,free if free else "NONE"))
# and a sweep over all 8192
print()
print("sweeping all 8192 branch selections for squares with rotation freedom ...")
from collections import Counter
cnt=Counter(); tot=0
for combo in itertools.product(*[range(len(contacts[p])) for p in pairs]):
    o=maxrot(combo); tot+=1
    for j in range(17):
        if o[j]>1e-7: cnt[j]+=1
    if tot%200==0: print("  ",tot,dict(cnt)); sys.stdout.flush()
print("FINAL: over %d branch selections, #selections in which square j can rotate:"%tot, dict(cnt))
