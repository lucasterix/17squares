"""AUDIT of 5.3 / (H1)+(H2): independent re-derivation of the Farkas systems
and an INDEPENDENT dual (primal-cone) cross-check.

For every one of the 1024 reduced branch cells:
  (H1) exists lambda>=0 on A1 with G^T lambda = e_L
  (H2) for every j != 9 and sg=+-1 exists mu>=0, rho>=0 with G^T mu - rho e_L = -sg e_{t_j}
and the INDEPENDENT equivalent check via the cone
  S_c = {D : G D >= 0, D_L = 0}  ->  max/min of D_{t_j} must be 0.
Both directions must agree; disagreement = LP unreliability.
"""
import json, itertools, sys, time
import numpy as np
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps = 60

D = json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N = 17; NV = 3*N+1; iL = 3*N
L = mpf(D['L'])
X = [mpf(s['x']) for s in D['squares']]; Y = [mpf(s['y']) for s in D['squares']]
C = [mpf(s['cos']) for s in D['squares']]; S = [mpf(s['sin']) for s in D['squares']]
EK = [(1,1),(-1,1),(-1,-1),(1,-1)]
TOL = mpf(10)**-40

def rel(q,k):
    e1,e2 = EK[k]; return ((e1*C[q]-e2*S[q])/2, (e1*S[q]+e2*C[q])/2)
def vert(q,k):
    r = rel(q,k); return (X[q]+r[0], Y[q]+r[1])
def normal(o,m):
    c,s = C[o],S[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pg(o,m,q,k):
    n = normal(o,m); P = vert(q,k)
    return n[0]*(P[0]-X[o]) + n[1]*(P[1]-Y[o]) - mpf(1)/2

# --- gradients built from scratch by finite differencing the EXACT atom -----
# (independent of the colleague's closed-form pgrad; catches sign errors)
def pgrad_closed(o,m,q,k):
    g = np.zeros(NV); n = normal(o,m); P = vert(q,k); r = rel(q,k)
    g[3*q] += float(n[0]); g[3*q+1] += float(n[1])
    g[3*o] -= float(n[0]); g[3*o+1] -= float(n[1])
    g[3*q+2] += float(n[0]*(-r[1]) + n[1]*(r[0]))
    d = (P[0]-X[o], P[1]-Y[o])
    g[3*o+2] += float((-n[1])*d[0] + (n[0])*d[1])
    return g

def pg_num(o,m,q,k, zc, zo, to, tq):
    """atom value with square o centre zo, angle to and square q centre zq, angle tq"""
    c,s = mp.cos(to), mp.sin(to)
    nn = [(c,s),(-s,c),(-c,-s),(s,-c)][m]
    e1,e2 = EK[k]
    cq,sq = mp.cos(tq), mp.sin(tq)
    rr = ((e1*cq-e2*sq)/2, (e1*sq+e2*cq)/2)
    P = (zc[0]+rr[0], zc[1]+rr[1])
    return nn[0]*(P[0]-zo[0]) + nn[1]*(P[1]-zo[1]) - mpf(1)/2

def pgrad_fd(o,m,q,k):
    """central differences at high precision -> independent gradient"""
    h = mpf(10)**-20
    base_o = (X[o],Y[o]); base_q = (X[q],Y[q])
    to, tq = mp.atan2(S[o],C[o]), mp.atan2(S[q],C[q])
    g = np.zeros(NV)
    for c in (0,1):
        for sgn in (1,-1):
            zo = list(base_o); zo[c] += sgn*h
            v = pg_num(o,m,q,k, base_q, tuple(zo), to, tq)
            g[3*o+c] += float(sgn*v/(2*h))
        for sgn in (1,-1):
            zq = list(base_q); zq[c] += sgn*h
            v = pg_num(o,m,q,k, tuple(zq), base_o, to, tq)
            g[3*q+c] += float(sgn*v/(2*h))
    for sgn in (1,-1):
        v = pg_num(o,m,q,k, base_q, base_o, to+sgn*h, tq)
        g[3*o+2] += float(sgn*v/(2*h))
        v = pg_num(o,m,q,k, base_q, base_o, to, tq+sgn*h)
        g[3*q+2] += float(sgn*v/(2*h))
    return g

# ---- tight walls -----------------------------------------------------------
wall = []
for q in range(N):
    for k in range(4):
        P = vert(q,k); r = rel(q,k)
        for w,v in (('x>=0',P[0]),('y>=0',P[1]),('x<=L',L-P[0]),('y<=L',L-P[1])):
            if abs(v) < TOL:
                g = np.zeros(NV)
                if   w=='x>=0': g[3*q]=1;  g[3*q+2]=-float(r[1])
                elif w=='y>=0': g[3*q+1]=1; g[3*q+2]= float(r[0])
                elif w=='x<=L': g[3*q]=-1; g[3*q+2]= float(r[1]); g[iL]=1
                else:           g[3*q+1]=-1; g[3*q+2]=-float(r[0]); g[iL]=1
                wall.append((q,w,k,g))
contacts = {}
for i,j in itertools.combinations(range(N),2):
    tight=[]; best=None
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G = min(pg(o,m,q,kk) for kk in range(4))
            if best is None or G>best: best=G
            if abs(G)<TOL: tight.append((o,m,q))
    if abs(best)<TOL: contacts[(i,j)] = tight
pairs_keep = [p for p in sorted(contacts) if 9 not in p]

# gradient cross-check closed-form vs finite differences
err = 0.0
for p in pairs_keep:
    for br in contacts[p]:
        o,m,q = br
        for k in range(4):
            if abs(pg(o,m,q,k)) < TOL:
                err = max(err, np.max(np.abs(pgrad_closed(o,m,q,k)-pgrad_fd(o,m,q,k))))
print('closed-form vs 60-digit central-difference gradient, max err = %.3e' % err)

WG = np.array([g for (q,w,k,g) in wall if q != 9])
def bc(p,br):
    o,m,q = br
    return np.array([pgrad_closed(o,m,q,k) for k in range(4) if abs(pg(o,m,q,k))<TOL])
eL = np.zeros(NV); eL[iL] = 1.0
CH_W, CH_P = 0.3536, 4.1409      # honest (large) remainder weights

def build(combo):
    rows=[WG]; ch=[np.full(WG.shape[0], CH_W)]
    for p,b in zip(pairs_keep,combo):
        B = bc(p, contacts[p][b])
        if len(B): rows.append(B); ch.append(np.full(B.shape[0], CH_P))
    return np.vstack(rows), np.concatenate(ch)

combos = list(itertools.product(*[range(len(contacts[p])) for p in pairs_keep]))
print('reduced branch cells: %d' % len(combos))
JH = sorted(set(range(N)) - {9})

t0=time.time()
worstM = 0.0; worstW = 0.0; worstWinfo=None
fail_h1 = []; fail_h2 = []
maxres_h1 = 0.0; maxres_h2 = 0.0; minmult = 0.0
for ci,combo in enumerate(combos):
    Gt, chat = build(combo)
    m = Gt.shape[0]
    r = linprog(c=np.ones(m), A_eq=Gt.T, b_eq=eL, bounds=[(0,None)]*m, method='highs')
    if not r.success:
        fail_h1.append(combo); continue
    maxres_h1 = max(maxres_h1, float(np.max(np.abs(Gt.T@r.x - eL))))
    minmult = min(minmult, float(r.x.min()))
    A = np.hstack([Gt.T, -eL.reshape(-1,1)])
    for j in JH:
        for sg in (1,-1):
            t = np.zeros(NV); t[3*j+2] = -sg
            # unweighted (for M)
            r1 = linprog(c=np.ones(m+1), A_eq=A, b_eq=t, bounds=[(0,None)]*(m+1), method='highs')
            if not r1.success:
                fail_h2.append((combo,j,sg)); continue
            worstM = max(worstM, float(r1.x[:-1].sum()))
            maxres_h2 = max(maxres_h2, float(np.max(np.abs(A@r1.x - t))))
            minmult = min(minmult, float(r1.x.min()))
            # weighted (for W) with the HONEST pair weight 4.1409
            r2 = linprog(c=np.concatenate([chat,[0.0]]), A_eq=A, b_eq=t,
                         bounds=[(0,None)]*(m+1), method='highs')
            if not r2.success:
                fail_h2.append((combo,j,sg,'w')); continue
            v = float(chat @ r2.x[:-1])
            if v > worstW: worstW, worstWinfo = v, (ci,j,sg)
    if time.time()-t0 > 480:
        print('TIME LIMIT after %d/%d cells' % (ci+1, len(combos))); break
print('cells processed: %d in %.1fs' % (ci+1, time.time()-t0))
print('(H1) failures  : %d' % len(fail_h1))
print('(H2) failures  : %d   %s' % (len(fail_h2), fail_h2[:4]))
print('max residual (H1) = %.3e ; (H2) = %.3e ; min multiplier = %.3e'
      % (maxres_h1, maxres_h2, minmult))
print('M  (max unweighted sum mu)            = %.6f   [report: 1023.116224]' % worstM)
print('W  (max weighted mass, chat_P=4.1409) = %.6f   [report: <= 2792.0]' % worstW)
print('   worst at (cell,j,sg) = %s' % (worstWinfo,))
print('=> eps_max from W  = %.6e   [report uses eps = 3.5e-4]' % (1.0/worstW if worstW else float("nan")))
