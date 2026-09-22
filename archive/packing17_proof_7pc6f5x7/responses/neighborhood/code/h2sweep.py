"""(H2) sweep at the 17-square candidate: for every one of the 8192 branch
   selections, is every rotation blocked at FIRST order inside the dL<=0 cone?
   (H2) for square j  <=>  Delta theta_j = 0 on S_c = {grad g.Delta>=0, dL=0}."""
import json, itertools, numpy as np, sys, time, pickle
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps=60
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s['x']) for s in D['squares']]; Y=[mpf(s['y']) for s in D['squares']]
C=[mpf(s['cos']) for s in D['squares']]; S=[mpf(s['sin']) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]
def rel(q,k):
    e1,e2=EK[k]; c,s=C[q],S[q]; return ((e1*c-e2*s)/2,(e1*s+e2*c)/2)
def vert(q,k):
    r=rel(q,k); return (X[q]+r[0], Y[q]+r[1])
def normal(o,m):
    c,s=C[o],S[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def Jv(v): return (-v[1],v[0])
EPS=mpf(10)**-40

# ---- tight wall constraints and their gradients ---------------------------
wall_tight=[]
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
                wall_tight.append((('W',q,w,k),g))
# ---- contact pairs, tight branches, tight vertex constraints --------------
def pg(o,m,q,k):
    n=normal(o,m); P=vert(q,k)
    return n[0]*(P[0]-X[o])+n[1]*(P[1]-Y[o])-mpf(1)/2
def pgrad(o,m,q,k):
    g=np.zeros(NV); n=normal(o,m); P=vert(q,k); r=rel(q,k)
    g[3*q]+=float(n[0]); g[3*q+1]+=float(n[1])
    g[3*o]-=float(n[0]); g[3*o+1]-=float(n[1])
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
branchcons={}
for (i,j),tb in contacts.items():
    for br in tb:
        o,m,q=br
        cs=[(('P',o,m,q,k), pgrad(o,m,q,k)) for k in range(4) if abs(pg(o,m,q,k))<EPS]
        branchcons[(i,j,br)]=cs
pairs=sorted(contacts.keys())
print('tight wall constraints: %d ; contact pairs: %d ; product of branch counts: %d'
      %(len(wall_tight),len(pairs),int(np.prod([len(contacts[p]) for p in pairs]))))

WG=np.array([g for _,g in wall_tight])
rng=np.random.default_rng(99)
rvec=np.zeros(NV); rvec[[3*j+2 for j in range(N)]]=rng.normal(size=N)
eL=np.zeros(NV); eL[iL]=1.0

def rot_free(Gt):
    """max and min of r.Dtheta over {Gt.D>=0, D_L=0, |D|inf<=1}."""
    out=[]
    for sgn in (1,-1):
        res=linprog(c=-sgn*rvec, A_ub=-Gt, b_ub=np.zeros(Gt.shape[0]),
                    A_eq=eL.reshape(1,-1), b_eq=[0.0], bounds=[(-1,1)]*NV, method='highs')
        out.append(sgn*(rvec@res.x) if res.success else np.nan)
    return out

def theta_free_detail(Gt):
    free=[]
    for j in range(N):
        c=np.zeros(NV); c[3*j+2]=1.0; mx=mn=0.0
        for sgn in (1,-1):
            res=linprog(c=-sgn*c, A_ub=-Gt, b_ub=np.zeros(Gt.shape[0]),
                        A_eq=eL.reshape(1,-1), b_eq=[0.0], bounds=[(-1,1)]*NV, method='highs')
            v=sgn*(c@res.x) if res.success else np.nan
            if sgn==1: mx=v
            else: mn=v
        if max(abs(mx),abs(mn))>1e-8: free.append((j,round(float(mx),6),round(float(mn),6)))
    return free

t0=time.time(); bad=[]; n_done=0
combos=list(itertools.product(*[range(len(contacts[p])) for p in pairs]))
print('sweeping %d branch selections...'%len(combos))
for ci,combo in enumerate(combos):
    rows=[WG]
    for p,bi in zip(pairs,combo):
        br=contacts[p][bi]
        cs=branchcons[(p[0],p[1],br)]
        if cs: rows.append(np.array([g for _,g in cs]))
    Gt=np.vstack(rows)
    mx,mn=rot_free(Gt)
    n_done+=1
    if (not np.isfinite(mx)) or (not np.isfinite(mn)) or max(abs(mx),abs(mn))>1e-8:
        bad.append((ci,combo,float(mx),float(mn),Gt.shape[0]))
    if time.time()-t0>780:
        print('TIME LIMIT after %d/%d'%(n_done,len(combos))); break
print('screened %d selections in %.1fs ; selections with a FREE rotation in the dL=0 cone: %d'
      %(n_done,time.time()-t0,len(bad)))
for rec in bad[:12]:
    ci,combo,mx,mn,nr=rec
    rows=[WG]
    for p,bi in zip(pairs,combo):
        cs=branchcons[(p[0],p[1],contacts[p][bi])]
        if cs: rows.append(np.array([g for _,g in cs]))
    Gt=np.vstack(rows)
    print('  combo#%d  screen(max,min)=(%.4g,%.4g) ntight=%d  free thetas: %s'
          %(ci,mx,mn,nr,theta_free_detail(Gt)))
pickle.dump(dict(bad=bad,n_done=n_done,pairs=pairs,contacts=contacts),
            open('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_h2.pkl','wb'))
