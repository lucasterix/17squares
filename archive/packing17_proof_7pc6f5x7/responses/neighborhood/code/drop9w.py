"""Sharpened epsilon: minimise the REMAINDER-WEIGHTED certificate mass
   sum_k chat_k mu_k  (chat = 3.311 for pair atoms, 0.354 for wall atoms)
   instead of sum_k mu_k.  Theorem 3a then needs eps * max(sum chat_k mu_k) < 1."""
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
wallG=[]; wallQ=[]
for q in range(N):
    for k in range(4):
        P=vert(q,k); r=rel(q,k)
        for w,val in (('x>=0',P[0]),('y>=0',P[1]),('x<=L',L-P[0]),('y<=L',L-P[1])):
            if abs(val)<EPS and q!=9:
                g=np.zeros(NV)
                if w=='x>=0': g[3*q]=1; g[3*q+2]=-float(r[1])
                elif w=='y>=0': g[3*q+1]=1; g[3*q+2]=float(r[0])
                elif w=='x<=L': g[3*q]=-1; g[3*q+2]=float(r[1]); g[iL]=1
                else: g[3*q+1]=-1; g[3*q+2]=-float(r[0]); g[iL]=1
                wallG.append(g); wallQ.append(q)
WG=np.array(wallG)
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
pairs_keep=[p for p in sorted(contacts) if 9 not in p]
def bc(p,br):
    o,m,q=br; return np.array([pgrad(o,m,q,k) for k in range(4) if abs(pg(o,m,q,k))<EPS])
eL=np.zeros(NV); eL[iL]=1.0
CH_W, CH_P = 0.3536, 3.311
t0=time.time(); worst=0.0; worstinfo=None
combos=list(itertools.product(*[range(len(contacts[p])) for p in pairs_keep]))
for combo in combos:
    blocks=[WG]; ch=[np.full(WG.shape[0],CH_W)]
    for p,b in zip(pairs_keep,combo):
        B=bc(p,contacts[p][b])
        if len(B): blocks.append(B); ch.append(np.full(B.shape[0],CH_P))
    Gt=np.vstack(blocks); chat=np.concatenate(ch)
    J=sorted(set(q for q in wallQ)|{o for p,b in zip(pairs_keep,combo) for (o,m,q) in [contacts[p][b]]}
             |{q for p,b in zip(pairs_keep,combo) for (o,m,q) in [contacts[p][b]]})
    A=np.hstack([Gt.T,-eL.reshape(-1,1)])
    for j in J:
        for sg in (1,-1):
            t=np.zeros(NV); t[3*j+2]=-sg
            r=linprog(c=np.concatenate([chat,[0.0]]),A_eq=A,b_eq=t,
                      bounds=[(0,None)]*(Gt.shape[0]+1),method='highs')
            if not r.success: print('FAIL',combo,j,sg); sys.exit(1)
            v=float(chat@r.x[:-1])
            if v>worst: worst=v; worstinfo=(j,sg,combo[:4])
    if time.time()-t0>600: print('partial after %d combos'%(combos.index(combo)+1)); break
print('weighted max certificate mass  W = %.6f   (worst square,sign = %s)'%(worst,worstinfo))
print('sharpened eps from W           = %.6e'%(0.999/worst))
