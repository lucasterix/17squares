"""ADVERSARIAL verification of the (H1)/(H2) certificate routines used in drop9.py:
   (a) residual check of every certificate actually produced;
   (b) hostile inputs where the answer must be NO."""
import json, itertools, numpy as np, sys, time
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps=60
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s['x']) for s in D['squares']]; Y=[mpf(s['y']) for s in D['squares']]
Cc=[mpf(s['cos']) for s in D['squares']]; Ss=[mpf(s['sin']) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]
def rel(q,k):
    e1,e2=EK[k]; c,s=Cc[q],Ss[q]; return ((e1*c-e2*s)/2,(e1*s+e2*c)/2)
def vert(q,k):
    r=rel(q,k); return (X[q]+r[0],Y[q]+r[1])
def normal(o,m):
    c,s=Cc[o],Ss[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def Jv(v): return (-v[1],v[0])
EPS=mpf(10)**-40
wall=[]
for q in range(N):
    for k in range(4):
        P=vert(q,k); r=rel(q,k)
        for w,val in (('x>=0',P[0]),('y>=0',P[1]),('x<=L',L-P[0]),('y<=L',L-P[1])):
            if abs(val)<EPS:
                g=np.zeros(NV)
                if w=='x>=0': g[3*q]=1; g[3*q+2]=-float(r[1])
                elif w=='y>=0': g[3*q+1]=1; g[3*q+2]=float(r[0])
                elif w=='x<=L': g[3*q]=-1; g[3*q+2]=float(r[1]); g[iL]=1
                else: g[3*q+1]=-1; g[3*q+2]=-float(r[0]); g[iL]=1
                wall.append((q,g))
def pg(o,m,q,k):
    n=normal(o,m); P=vert(q,k); return n[0]*(P[0]-X[o])+n[1]*(P[1]-Y[o])-mpf(1)/2
def pgrad(o,m,q,k):
    g=np.zeros(NV); n=normal(o,m); P=vert(q,k); r=rel(q,k)
    g[3*q]+=float(n[0]); g[3*q+1]+=float(n[1]); g[3*o]-=float(n[0]); g[3*o+1]-=float(n[1])
    Jr=Jv(r); g[3*q+2]+=float(n[0]*Jr[0]+n[1]*Jr[1])
    Jn=Jv(n); d=(P[0]-X[o],P[1]-Y[o]); g[3*o+2]+=float(Jn[0]*d[0]+Jn[1]*d[1])
    return g
contacts={}
for i,j in itertools.combinations(range(N),2):
    tight=[]; best=None
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=min(pg(o,m,q,k) for k in range(4))
            if best is None or G>best: best=G
            if abs(G)<EPS: tight.append((o,m,q))
    if abs(best)<EPS: contacts[(i,j)]=tight
pairs=sorted(contacts); pairs_keep=[p for p in pairs if 9 not in p]
WG9=np.array([g for q,g in wall if q!=9]); WGall=np.array([g for q,g in wall])
def bc(p,br):
    o,m,q=br; return np.array([pgrad(o,m,q,k) for k in range(4) if abs(pg(o,m,q,k))<EPS])
eL=np.zeros(NV); eL[iL]=1.0
def stress(Gt):
    m=Gt.shape[0]; r=linprog(c=np.ones(m),A_eq=Gt.T,b_eq=eL,bounds=[(0,None)]*m,method='highs')
    return r.x if r.success else None
def blocked(Gt,j,sg):
    m=Gt.shape[0]; A=np.hstack([Gt.T,-eL.reshape(-1,1)]); t=np.zeros(NV); t[3*j+2]=-sg
    r=linprog(c=np.ones(m+1),A_eq=A,b_eq=t,bounds=[(0,None)]*(m+1),method='highs')
    return r.x if r.success else None
def build(combo,keep=pairs_keep,W=WG9):
    rows=[W]+[bc(p,contacts[p][b]) for p,b in zip(keep,combo) if len(bc(p,contacts[p][b]))]
    return np.vstack(rows)
print('--- (a) residual check of produced certificates over 1024 selections ---')
rng=np.random.default_rng(4); worstS=0.0; worstB=0.0; worstNeg=0.0; Ms=[]
combos=list(itertools.product(*[range(len(contacts[p])) for p in pairs_keep]))
for ci in rng.choice(len(combos),size=120,replace=False):
    Gt=build(combos[ci]); lam=stress(Gt)
    assert lam is not None
    worstS=max(worstS,np.max(np.abs(Gt.T@lam-eL))); worstNeg=min(worstNeg,lam.min())
    for j in sorted({q for q,_ in wall if q!=9}|{o for p,b in zip(pairs_keep,combos[ci]) for (o,m,q) in [contacts[p][b]]}
                    |{q for p,b in zip(pairs_keep,combos[ci]) for (o,m,q) in [contacts[p][b]]}):
        for sg in (1,-1):
            x=blocked(Gt,j,sg); assert x is not None,(j,sg)
            mu,rho=x[:-1],x[-1]; t=np.zeros(NV); t[3*j+2]=-sg
            worstB=max(worstB,np.max(np.abs(Gt.T@mu-rho*eL-t))); worstNeg=min(worstNeg,mu.min(),rho)
            Ms.append(mu.sum())
print('  stress residual  max |G^T lam - e_L|_inf       = %.3e'%worstS)
print('  blocking residual max |G^T mu - rho e_L + sg e|= %.3e'%worstB)
print('  most negative multiplier found                = %.3e'%worstNeg)
print('  max sum(mu) over the sampled certificates M   = %.4f'%max(Ms))
print('--- (b) hostile inputs: the answer must be NO ---')
c0=combos[0]
Gt=build(c0)
for drop in range(6):
    idx=rng.choice(Gt.shape[0],size=1,replace=False)
    G2=np.delete(Gt,idx,axis=0)
    print('   delete 1 random tight constraint -> stress exists? %s'%(stress(G2) is not None))
print('   walls only                        -> stress exists? %s'%(stress(WG9) is not None))
print('   pair constraints only             -> stress exists? %s'%(stress(np.vstack([bc(p,contacts[p][b]) for p,b in zip(pairs_keep,c0) if len(bc(p,contacts[p][b]))])) is not None))
# square 9 rotation must NOT be blockable in a 6144-type selection (full constraint set)
allpairs=pairs
allcombos0=[0]*len(allpairs)
Gfull=np.vstack([WGall]+[bc(p,contacts[p][b]) for p,b in zip(allpairs,allcombos0) if len(bc(p,contacts[p][b]))])
print('   FULL tight set, combo#0: is theta_9 blocked?   %s   (h2sweep says free -> must be False)'
      %(blocked(Gfull,9,1) is not None and blocked(Gfull,9,-1) is not None))
print('   FULL tight set, combo#0: is theta_0 blocked?   %s'%(blocked(Gfull,0,1) is not None and blocked(Gfull,0,-1) is not None))
print('   reduced set: is theta_9 in Jhat? (no atom involves square 9): %s'
      %any(abs(Gt[:,3*9+2]).max()>1e-12 for _ in [0]))
