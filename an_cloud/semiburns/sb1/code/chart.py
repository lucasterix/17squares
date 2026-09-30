"""sb1-chart: anchored anisotropic chart distance to Burns (FLOAT tool; exact version is for sb2)."""
import json, math
import numpy as np
from fractions import Fraction as F
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
P2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
BURNS_F2=P2+'/E/le4-atlas-exact/data/burns_F2_exact.json'
WORD=[3,14,1,4,6,8,11,10,9,13,16]
BLOCK=[14,1,4,11,10]; FRAMEW=[3,6,8,9,13,16]
def wrap90(a):   # radians -> (-pi/4, pi/4]
    return (a+math.pi/4)%(math.pi/2)-math.pi/4
def load_exact(fn):
    d=json.load(open(fn)); X=[]
    for s in d['squares']:
        x=float(F(s['x'])); y=float(F(s['y']))
        th=math.atan2(float(F(s['sin'])),float(F(s['cos'])))
        X.append((x,y,wrap90(th)))
    return float(F(d['L'])), np.array(X)
def d4(X, L, g):
    x,y,t=X[:,0],X[:,1],X[:,2]
    if g==0: return np.c_[x,y,t]
    if g==1: return np.c_[L-x,y,-t]
    if g==2: return np.c_[x,L-y,-t]
    if g==3: return np.c_[L-x,L-y,t]
    if g==4: return np.c_[y,x,-t]
    if g==5: return np.c_[L-y,x,t]
    if g==6: return np.c_[y,L-x,t]
    if g==7: return np.c_[L-y,L-x,-t]
def cost(Pg, R, core, rp, ra):
    """C[i,j] = normalised pose distance of reference core square core[i] to square j of Pg"""
    rp=np.broadcast_to(np.asarray(rp,float),(len(core),)); ra=np.broadcast_to(np.asarray(ra,float),(len(core),))
    Rc=R[core]
    dx=np.abs(Rc[:,None,0]-Pg[None,:,0]); dy=np.abs(Rc[:,None,1]-Pg[None,:,1])
    dt=np.abs(np.vectorize(wrap90)(Rc[:,None,2]-Pg[None,:,2]))
    return np.maximum(np.maximum(dx,dy)/rp[:,None], dt/ra[:,None])
def bottleneck(C):
    vals=np.unique(C); lo,hi=0,len(vals)-1
    def ok(v):
        M=csr_matrix((C<=v).astype(np.int8)); m=maximum_bipartite_matching(M,perm_type='column')
        return (m>=0).all(), m
    while lo<hi:
        mid=(lo+hi)//2
        if ok(vals[mid])[0]: hi=mid
        else: lo=mid+1
    return vals[lo], ok(vals[lo])[1]
def chart_dist(P, L, R, core, rp=1.0, ra=1.0, gs=range(8)):
    best=(np.inf,None,None)
    for g in gs:
        Pg=d4(P,L,g); v,m=bottleneck(cost(Pg,R,core,rp,ra))
        if v<best[0]: best=(v,g,m)
    return best
def burns_ref():
    return load_exact(BURNS_F2)
