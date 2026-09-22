"""KEY TEST. Let A1 = tight constraints at the candidate that do NOT involve
   square 9.  Does (H1) [stress] hold with support in A1, and does (H2)
   [first-order rotation blocking] hold for every square occurring in A1,
   using only A1 ?  If yes for every branch selection, Theorem 3a applies and
   square 9 (the only square with a free rotation) never enters the argument."""
import json, itertools, numpy as np, sys, time, pickle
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
DROP=9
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
                wall.append((('W',q,w,k),g,{q}))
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
pairs=sorted(contacts.keys())
pairs_keep=[p for p in pairs if DROP not in p]
print('contact pairs: %d ; keeping %d after dropping square %d ; branch selections: %d'
      %(len(pairs),len(pairs_keep),DROP,int(np.prod([len(contacts[p]) for p in pairs_keep]))))
WG=np.array([g for tag,g,sq in wall if DROP not in sq])
print('tight wall constraints kept: %d (of %d)'%(len(WG),len(wall)))
branchcons={}
for p in pairs_keep:
    for br in contacts[p]:
        o,m,q=br
        branchcons[(p,br)]=np.array([pgrad(o,m,q,k) for k in range(4) if abs(pg(o,m,q,k))<EPS])
eL=np.zeros(NV); eL[iL]=1.0
def stress(Gt):
    m=Gt.shape[0]
    r=linprog(c=np.ones(m),A_eq=Gt.T,b_eq=eL,bounds=[(0,None)]*m,method='highs')
    return r.x if r.success else None
def blocked(Gt,j):
    """need mu>=0, rho>=0 with sum mu grad - rho e_L = -sigma e_theta_j"""
    m=Gt.shape[0]; A=np.hstack([Gt.T,-eL.reshape(-1,1)]); out=[]
    for sg in (1,-1):
        t=np.zeros(NV); t[3*j+2]=-sg
        r=linprog(c=np.ones(m+1),A_eq=A,b_eq=t,bounds=[(0,None)]*(m+1),method='highs')
        if not r.success: return None
        out.append(r.x[:-1].sum())
    return max(out)
t0=time.time()
combos=list(itertools.product(*[range(len(contacts[p])) for p in pairs_keep]))
print('sweeping %d reduced branch selections'%len(combos))
worstM=0.0; nofail=True; nostress=0; nblock=0; done=0
for combo in combos:
    rows=[WG]+[branchcons[(p,contacts[p][bi])] for p,bi in zip(pairs_keep,combo)
               if len(branchcons[(p,contacts[p][bi])])]
    Gt=np.vstack(rows)
    lam=stress(Gt)
    done+=1
    if lam is None: nostress+=1; nofail=False; print('  NO STRESS for combo',combo); break
    J=sorted({q for (tag,g,sq) in wall if DROP not in sq for q in sq} |
             {o for p,bi in zip(pairs_keep,combo) for (o,m,q) in [contacts[p][bi]]} |
             {q for p,bi in zip(pairs_keep,combo) for (o,m,q) in [contacts[p][bi]]})
    for j in J:
        b=blocked(Gt,j)
        if b is None:
            nblock+=1; nofail=False
            print('  (H2) FAILS for square %d, combo %s'%(j,combo)); break
        worstM=max(worstM,b)
    if time.time()-t0>720:
        print('TIME LIMIT after %d/%d'%(done,len(combos))); break
    if not nofail: break
print('reduced sweep: %d/%d selections done in %.1fs'%(done,len(combos),time.time()-t0))
print('ALL (H1)+(H2) HOLD with square %d dropped : %s'%(DROP,nofail))
print('max certificate weight M over all selections and all squares = %.6f'%worstM)
pickle.dump(dict(worstM=worstM,ok=nofail,done=done,total=len(combos)),
            open('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_drop9.pkl','wb'))
