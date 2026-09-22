"""Can T2 AS LITERALLY STATED be broken?  T2 says: z* admissible, A_0 = the atoms
of a FIXED BRANCH SYSTEM vanishing at z*, lambda>=0 a stress on A_0  =>  trace >= 1/2.
It never requires ADM_B(z*) to hold, i.e. that the selected branch actually separates.

Here I minimise the TRUE trace  sum_k lambda_k * c_k  (c_k = the real diagonal
second-derivative sum of atom k) over all stresses supported on vanishing atoms
where each contact pair may use ANY branch that has a vanishing atom.
"""
import json, itertools
import numpy as np
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps=60
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s['x']) for s in D['squares']]; Y=[mpf(s['y']) for s in D['squares']]
C=[mpf(s['cos']) for s in D['squares']]; S=[mpf(s['sin']) for s in D['squares']]
TH=[float(mpf(s['theta'])) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]; TOL=mpf(10)**-40; VTOL=mpf(10)**-30
def rel(q,k):
    a,b=EK[k]; return ((a*C[q]-b*S[q])/2,(a*S[q]+b*C[q])/2)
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
def phi(t): return 0.5*(abs(np.cos(t))+abs(np.sin(t)))
# TRUE diagonal trace contribution of an atom = d2/dto^2 + d2/dtq^2
def pair_trace(o,m,q,k):
    n=nrm(o,m); P=vert(q,k); r=rel(q,k)
    d=(P[0]-X[o],P[1]-Y[o])
    dto2 = float(-n[0]*d[0]-n[1]*d[1])          # <J^2 n, P-a_o> = -<n,P-a_o>
    dtq2 = float(n[0]*(-r[0])+n[1]*(-r[1]))     # <n, J^2 r> = -<n,r>
    return dto2+dtq2
def wall_trace(q,w,k):
    r=rel(q,k)
    return float({'x>=0':-r[0],'y>=0':-r[1],'x<=L':r[0],'y<=L':r[1]}[w])
atoms=[]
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
                atoms.append((('W',q,w,k), g, wall_trace(q,w,k), phi(TH[q])))
contacts={}
for i,j in itertools.combinations(range(N),2):
    best=None; tight=[]
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=min(pg(o,m,q,kk) for kk in range(4))
            if best is None or G>best: best=G
            if abs(G)<TOL: tight.append((o,m,q))
    if abs(best)<TOL: contacts[(i,j)]=tight
# collect ALL vanishing pair atoms, separating or not, tagged by branch
pairatoms={}
for (i,j) in contacts:
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            sep = min(pg(o,m,q,kk) for kk in range(4)) > -TOL
            van = [k for k in range(4) if abs(pg(o,m,q,k))<VTOL]
            if van:
                pairatoms[(i,j,o,m,q)] = (sep, van)
nonsep=[key for key,(sep,van) in pairatoms.items() if not sep]
print('contact pairs with a vanishing atom on a NON-separating branch:')
seen=set()
for (i,j,o,m,q) in nonsep:
    seen.add((i,j))
print('   %d such (pair,branch) combos, covering %d of the %d contact pairs'
      %(len(nonsep), len(seen), len(contacts)))
for key in nonsep[:8]:
    i,j,o,m,q=key; sep,van=pairatoms[key]
    tv=[pair_trace(o,m,q,k) for k in van]
    print('     pair %2d-%-2d branch (%d,%d,%d) vanishing atoms %s  true trace terms %s   [report would use phi-1/2 = %+0.4f]'
          %(i,j,o,m,q,van,[round(t,4) for t in tv], phi(TH[q]-TH[o])-0.5))
eL=np.zeros(NV); eL[iL]=1.0
def min_trace(selection):
    """selection: dict pair -> (o,m,q).  Atom set = tight walls + vanishing atoms
       of the selected branch.  Minimise the TRUE trace over stresses."""
    rows=[a[1] for a in atoms]; tr=[a[2] for a in atoms]
    for p,(o,m,q) in selection.items():
        sep,van = pairatoms[(p[0],p[1],o,m,q)]
        for k in van:
            rows.append(pgrad(o,m,q,k)); tr.append(pair_trace(o,m,q,k))
    G=np.array(rows); c=np.array(tr)
    r=linprog(c=c, A_eq=G.T, b_eq=eL, bounds=[(0,None)]*len(rows), method='highs')
    if not r.success: return None
    return r.fun, r.x, G, c
# baseline: all branches separating (the report's hypothesis holds)
sel_ok={p:contacts[p][0] for p in contacts}
res=min_trace(sel_ok)
print()
print('min TRUE trace over all stresses, SEPARATING branch system   = %.12f  (T2: >= 0.5)'%res[0])
# hostile: replace as many pairs as possible by a non-separating branch with a vanishing atom
sel_bad=dict(sel_ok)
for (i,j,o,m,q) in nonsep:
    sel_bad[(i,j)]=(o,m,q)
res2=min_trace(sel_bad)
if res2 is None:
    print('hostile selection: no stress exists (T2 vacuous there)')
else:
    print('min TRUE trace, MAXIMALLY NON-SEPARATING branch system       = %.12f'%res2[0])
    if res2[0] < 0.5:
        print('   *** T2 AS LITERALLY STATED IS VIOLATED (trace < 1/2) ***')
    else:
        print('   T2 conclusion still holds numerically for this selection')
# try every single-pair swap
worst=(np.inf,None)
for key in nonsep:
    i,j,o,m,q=key
    sel=dict(sel_ok); sel[(i,j)]=(o,m,q)
    r=min_trace(sel)
    if r is not None and r[0]<worst[0]: worst=(r[0],key)
print('best single-pair non-separating swap: trace = %s at %s'%(worst[0],worst[1]))
