"""AUDIT of S52 (5.2) and a DUAL cross-check of (H2).

(a) For a random sample of the 8192 FULL branch cells, compute per square j the
    max and min of D_theta_j over S_c = {G D >= 0, D_L = 0, |D|inf <= 1}.
    The report claims: only theta_9 is ever free, in 6144 cells; 2048 cells have
    no free rotation at all.  This is the CONE side; (H2) is the Farkas side.
    They must agree.  Also exhaustively counts free/not-free over the sample.
(b) For the 1024 REDUCED cells (square 9 deleted) it checks the same on a
    sample: every theta_j (j != 9) must be pinned to 0 -- this is exactly (H2),
    verified by a different LP than the certificate LP.
(c) Hostile: deliberately remove one tight atom and check that a rotation
    becomes free (the routine must be able to say NO).
"""
import json, itertools, time, sys
import numpy as np
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps = 60
D = json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s['x']) for s in D['squares']]; Y=[mpf(s['y']) for s in D['squares']]
C=[mpf(s['cos']) for s in D['squares']]; S=[mpf(s['sin']) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]; TOL=mpf(10)**-40
def rel(q,k):
    e1,e2=EK[k]; return ((e1*C[q]-e2*S[q])/2,(e1*S[q]+e2*C[q])/2)
def vert(q,k):
    r=rel(q,k); return (X[q]+r[0],Y[q]+r[1])
def nrm(o,m):
    c,s=C[o],S[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pg(o,m,q,k):
    n=nrm(o,m); P=vert(q,k); return n[0]*(P[0]-X[o])+n[1]*(P[1]-Y[o])-mpf(1)/2
def pgrad(o,m,q,k):
    g=np.zeros(NV); n=nrm(o,m); P=vert(q,k); r=rel(q,k)
    g[3*q]+=float(n[0]); g[3*q+1]+=float(n[1]); g[3*o]-=float(n[0]); g[3*o+1]-=float(n[1])
    g[3*q+2]+=float(n[0]*(-r[1])+n[1]*r[0])
    d=(P[0]-X[o],P[1]-Y[o]); g[3*o+2]+=float(-n[1]*d[0]+n[0]*d[1])
    return g
wall=[]
for q in range(N):
    for k in range(4):
        P=vert(q,k); r=rel(q,k)
        for w,v in (('x>=0',P[0]),('y>=0',P[1]),('x<=L',L-P[0]),('y<=L',L-P[1])):
            if abs(v)<TOL:
                g=np.zeros(NV)
                if w=='x>=0': g[3*q]=1; g[3*q+2]=-float(r[1])
                elif w=='y>=0': g[3*q+1]=1; g[3*q+2]=float(r[0])
                elif w=='x<=L': g[3*q]=-1; g[3*q+2]=float(r[1]); g[iL]=1
                else: g[3*q+1]=-1; g[3*q+2]=-float(r[0]); g[iL]=1
                wall.append((q,g))
contacts={}
for i,j in itertools.combinations(range(N),2):
    tight=[]; best=None
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=min(pg(o,m,q,kk) for kk in range(4))
            if best is None or G>best: best=G
            if abs(G)<TOL: tight.append((o,m,q))
    if abs(best)<TOL: contacts[(i,j)]=tight
allpairs=sorted(contacts); keep=[p for p in allpairs if 9 not in p]
WGall=np.array([g for q,g in wall]); WG9=np.array([g for q,g in wall if q!=9])
def bc(p,br):
    o,m,q=br; return np.array([pgrad(o,m,q,k) for k in range(4) if abs(pg(o,m,q,k))<TOL])
eL=np.zeros(NV); eL[iL]=1.0
def free_thetas(Gt, tol=1e-7):
    out={}
    for j in range(N):
        c=np.zeros(NV); c[3*j+2]=1.0
        vv=[]
        for sgn in (1,-1):
            r=linprog(c=-sgn*c, A_ub=-Gt, b_ub=np.zeros(Gt.shape[0]),
                      A_eq=eL.reshape(1,-1), b_eq=[0.0], bounds=[(-1,1)]*NV, method='highs')
            vv.append(sgn*float(c@r.x) if r.success else np.nan)
        if max(abs(vv[0]),abs(vv[1]))>tol: out[j]=(vv[0],vv[1])
    return out
rng=np.random.default_rng(5)
print('=== (a) FULL cells (8192): sample of 200, which rotations are free in S_c ? ===')
combos_all=list(itertools.product(*[range(len(contacts[p])) for p in allpairs]))
print('    total full cells = %d' % len(combos_all))
cnt_none=0; cnt_only9=0; other=[]
t0=time.time()
sample=rng.choice(len(combos_all), size=200, replace=False)
for ci in sample:
    combo=combos_all[ci]
    rows=[WGall]+[bc(p,contacts[p][b]) for p,b in zip(allpairs,combo) if len(bc(p,contacts[p][b]))]
    Gt=np.vstack(rows)
    fr=free_thetas(Gt)
    if not fr: cnt_none+=1
    elif set(fr)=={9}: cnt_only9+=1
    else: other.append((ci,fr))
    if time.time()-t0>200: break
print('    sampled=%d  no free rotation=%d  only theta_9 free=%d  OTHER=%d'
      %(cnt_none+cnt_only9+len(other), cnt_none, cnt_only9, len(other)))
for o in other[:5]: print('      OTHER:', o)
print('    report claims 2048 cells with none and 6144 with only theta_9 '
      '(ratio 1:3) ; observed ratio %d:%d' % (cnt_none, cnt_only9))
print()
print('=== (b) REDUCED cells (1024, square 9 deleted): every theta_j (j!=9) pinned? ===')
combos_r=list(itertools.product(*[range(len(contacts[p])) for p in keep]))
bad=[]
t0=time.time(); ns=0
for ci in rng.choice(len(combos_r), size=120, replace=False):
    combo=combos_r[ci]
    rows=[WG9]+[bc(p,contacts[p][b]) for p,b in zip(keep,combo) if len(bc(p,contacts[p][b]))]
    Gt=np.vstack(rows)
    fr=free_thetas(Gt); ns+=1
    fr9={k:v for k,v in fr.items() if k!=9}
    if fr9: bad.append((ci,fr9))
    if time.time()-t0>150: break
print('    sampled=%d cells ; cells where some theta_j (j!=9) is NOT pinned: %d' % (ns,len(bad)))
for b in bad[:5]: print('      ', b)
print('    (theta_9 is trivially free on the reduced set: no atom involves it)')
print()
print('=== (c) hostile: delete one tight atom, a rotation must become free ===')
combo=combos_r[0]
rows=[WG9]+[bc(p,contacts[p][b]) for p,b in zip(keep,combo) if len(bc(p,contacts[p][b]))]
Gt=np.vstack(rows)
base=free_thetas(Gt); print('    intact reduced cell: free thetas (excl 9) =',
                            {k:v for k,v in base.items() if k!=9})
nf=0
for t in range(12):
    idx=rng.integers(Gt.shape[0])
    G2=np.delete(Gt,idx,axis=0)
    fr={k:v for k,v in free_thetas(G2).items() if k!=9}
    if fr: nf+=1
print('    deleting 1 random tight atom freed some theta_j (j!=9) in %d of 12 trials' % nf)
