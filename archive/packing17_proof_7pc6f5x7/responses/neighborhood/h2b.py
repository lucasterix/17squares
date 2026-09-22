import numpy as np, itertools
from scipy.optimize import linprog
from cons2 import *
from opt import loadz
z0,U=loadz(); EPS=1e-11
def bG(o,m,q): return min(gval(z0,('P',o,m,q,k)) for k in range(4))
wallact=[]
for q in range(17):
    for w in ['x>=0','y>=0','x<=L','y<=L']:
        v=[gval(z0,('W',q,w,k)) for k in range(4)]
        if abs(min(v))<EPS: wallact+=[('W',q,w,k) for k in range(4) if abs(v[k])<EPS]
contacts={}
for i,j in itertools.combinations(range(17),2):
    tb=[];b=-9
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=bG(o,m,q); b=max(b,G)
            if abs(G)<EPS: tb.append((o,m,q))
    if b<EPS: contacts[(i,j)]=tb
pairs=sorted(contacts)
i29=pairs.index((2,9)); i69=pairs.index((6,9))
def maxrot9(combo):
    cons=list(wallact)
    for p,ci in zip(pairs,combo):
        o,m,q=contacts[p][ci]
        cons+=[('P',o,m,q,k) for k in range(4) if abs(gval(z0,('P',o,m,q,k)))<EPS]
    A=np.vstack([np.array([ggrad(z0,c) for c in cons]), -np.eye(52)[51]])
    best=0.0
    for sg in (1,-1):
        c=np.zeros(52); c[3*9+2]=-sg
        r=linprog(c,A_ub=-A,b_ub=np.zeros(len(A)),bounds=[(-1,1)]*52,method='highs')
        if r.status==0: best=max(best,sg*r.x[29])
    return best
print("dependence of square-9 rotational freedom on the branches of pairs 2-9 and 6-9")
print("(other 20 pairs set to default and to a random alternative; both agree)")
import random
for base in [ [0]*22, None ]:
    rnd=[random.randrange(len(contacts[p])) for p in pairs] if base is None else list(base)
    print(" base =", "default" if base is not None else "random")
    for a in range(len(contacts[(2,9)])):
        for b in range(len(contacts[(6,9)])):
            cm=list(rnd); cm[i29]=a; cm[i69]=b
            v=maxrot9(tuple(cm))
            print("    2-9 -> %-12s  6-9 -> %-12s   max|dtheta_9| = %.4f"%(str(contacts[(2,9)][a]),str(contacts[(6,9)][b]),v))
