"""HOSTILE TEST of Theorem N17.

N17 claims: every admissible packing whose 16 squares (i != 9) lie within
eps = 3.5e-4 of the candidate (centres sup-norm, angles mod pi/2), square 9 and
L completely free, has L >= U.

By T1 the problem at FIXED angles is an LP in (centres, L).  So I take the exact
relaxation the theorem bounds -- 64 wall atoms of the 16 squares + the 4 vertex
atoms of ONE tight branch per contact pair (20 pairs), square 9 dropped entirely
-- and minimise L by LP for many angle perturbations delta inside the eps box,
searching hard for delta with LP value < U.  A single such delta REFUTES N17
(non-tight branches are unreachable: they fail by m' = 0.0558 >> Lip*eps).
"""
import json, itertools, sys, time
import numpy as np
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps = 60

D = json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N = 17
U = float(mpf(D['L']))
X = np.array([float(mpf(s['x'])) for s in D['squares']])
Y = np.array([float(mpf(s['y'])) for s in D['squares']])
TH = np.array([float(mpf(s['theta'])) for s in D['squares']])
Lm = mpf(D['L']); Xm=[mpf(s['x']) for s in D['squares']]; Ym=[mpf(s['y']) for s in D['squares']]
Cm=[mpf(s['cos']) for s in D['squares']]; Sm=[mpf(s['sin']) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]
TOL=mpf(10)**-40
def relm(q,k):
    e1,e2=EK[k]; return ((e1*Cm[q]-e2*Sm[q])/2,(e1*Sm[q]+e2*Cm[q])/2)
def vertm(q,k):
    r=relm(q,k); return (Xm[q]+r[0],Ym[q]+r[1])
def normm(o,m):
    c,s=Cm[o],Sm[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pgm(o,m,q,k):
    n=normm(o,m); P=vertm(q,k); return n[0]*(P[0]-Xm[o])+n[1]*(P[1]-Ym[o])-mpf(1)/2
contacts={}
for i,j in itertools.combinations(range(N),2):
    tight=[]; best=None
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=min(pgm(o,m,q,kk) for kk in range(4))
            if best is None or G>best: best=G
            if abs(G)<TOL: tight.append((o,m,q))
    if abs(best)<TOL: contacts[(i,j)]=tight
pairs_keep=[p for p in sorted(contacts) if 9 not in p]
SQ=[i for i in range(N) if i!=9]
POS={q:k for k,q in enumerate(SQ)}          # variable slot of square q
NVAR=2*len(SQ)+1                            # 32 centres + L
iL=NVAR-1
EPS=3.5e-4

def build_lp(theta):
    """rows A x <= b  encoding  -g(x) <= 0  for the chosen relaxation."""
    c=np.cos(theta); s=np.sin(theta)
    A=[]; b=[]
    def addrow(coef, const):
        # g = coef.x + const >= 0   ->   -coef.x <= const
        A.append(-coef); b.append(const)
    for q in SQ:
        for k in range(4):
            e1,e2=EK[k]
            rx=(e1*c[q]-e2*s[q])/2; ry=(e1*s[q]+e2*c[q])/2
            # x>=0 : a_x + rx >= 0
            r=np.zeros(NVAR); r[2*POS[q]]=1.0; addrow(r, rx)
            # y>=0
            r=np.zeros(NVAR); r[2*POS[q]+1]=1.0; addrow(r, ry)
            # L-a_x-rx>=0
            r=np.zeros(NVAR); r[2*POS[q]]=-1.0; r[iL]=1.0; addrow(r, -rx)
            # L-a_y-ry>=0
            r=np.zeros(NVAR); r[2*POS[q]+1]=-1.0; r[iL]=1.0; addrow(r, -ry)
    return A,b

def pair_rows(o,m,q,theta):
    c=np.cos(theta); s=np.sin(theta)
    n=[(c[o],s[o]),(-s[o],c[o]),(-c[o],-s[o]),(s[o],-c[o])][m]
    rows=[]
    for k in range(4):
        e1,e2=EK[k]
        rx=(e1*c[q]-e2*s[q])/2; ry=(e1*s[q]+e2*c[q])/2
        # g = <n, a_q + r - a_o> - 1/2
        r=np.zeros(NVAR)
        r[2*POS[q]]=n[0]; r[2*POS[q]+1]=n[1]
        r[2*POS[o]]-=n[0]; r[2*POS[o]+1]-=n[1]
        const = n[0]*rx+n[1]*ry-0.5
        rows.append((r,const))
    return rows

def lp_value(theta, combo):
    A,b = build_lp(theta)
    for p,bi in zip(pairs_keep,combo):
        o,m,q = contacts[p][bi]
        for r,const in pair_rows(o,m,q,theta):
            A.append(-r); b.append(const)
    A=np.array(A); b=np.array(b)
    cobj=np.zeros(NVAR); cobj[iL]=1.0
    lo=[]; hi=[]
    for q in SQ:
        lo += [X[q]-EPS, Y[q]-EPS]; hi += [X[q]+EPS, Y[q]+EPS]
    lo.append(0.0); hi.append(None)
    res=linprog(c=cobj, A_ub=A, b_ub=b, bounds=list(zip(lo,hi)), method='highs')
    return res.fun if res.success else np.inf

combos=list(itertools.product(*[range(len(contacts[p])) for p in pairs_keep]))
print('U = %.17f' % U)
print('cells = %d ; variables = %d' % (len(combos), NVAR))

# ---- sanity: delta = 0 -----------------------------------------------------
th0=TH.copy()
t0=time.time()
vals=[lp_value(th0,cb) for cb in combos]
vals=np.array(vals)
print('delta=0 : min over all %d cells of LP value = %.17f   (U - v = %.3e)  [%.1fs]'
      % (len(combos), vals.min(), U-vals.min(), time.time()-t0))
best_cell=int(np.argmin(vals))
print('           argmin cell #%d ; number of cells attaining the min: %d'
      % (best_cell, int((vals < vals.min()+1e-12).sum())))

# ---- hostile search over the angle box, on the most permissive cells -------
rng=np.random.default_rng(20240920)
order=np.argsort(vals)[:24]          # 24 most permissive cells
print('searching angle perturbations on the %d most permissive cells' % len(order))
best=(np.inf,None)
t0=time.time()
def val_over(th):
    return min(lp_value(th,combos[ci]) for ci in order)
# (a) pure random deltas
for trial in range(300):
    d=rng.uniform(-EPS,EPS,size=N); d[9]=0.0
    v=val_over(TH+d)
    if v<best[0]: best=(v,d.copy())
    if time.time()-t0>150: break
print('(a) random deltas : trials=%d  best LP value = %.17f  (U - v = %.3e)'
      % (trial+1, best[0], U-best[0]))
# (b) coordinate descent from the best random delta
d=best[1] if best[1] is not None else np.zeros(N)
cur=best[0]
t0=time.time()
step=EPS
while step>EPS/64 and time.time()-t0<200:
    improved=False
    for j in SQ:
        for sgn in (1,-1):
            dd=d.copy(); dd[j]=np.clip(dd[j]+sgn*step,-EPS,EPS)
            v=val_over(TH+dd)
            if v<cur-1e-15:
                cur=v; d=dd; improved=True
    if not improved: step/=2
print('(b) coordinate descent : best LP value = %.17f  (U - v = %.3e)' % (cur, U-cur))
# (c) extreme corners of the angle box
t0=time.time(); bestc=np.inf
for trial in range(200):
    d=rng.choice([-EPS,0.0,EPS],size=N); d[9]=0.0
    v=val_over(TH+d)
    bestc=min(bestc,v)
    if time.time()-t0>120: break
print('(c) box corners : trials=%d  best LP value = %.17f  (U - v = %.3e)' % (trial+1,bestc,U-bestc))
print()
print('VERDICT: an escape requires LP value < U - 1e-12.  best found = %.17f'
      % min(best[0],cur,bestc))
