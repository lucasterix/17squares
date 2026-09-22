"""AUDIT: independent recomputation of the candidate's contact structure,
the margins m' and the Lipschitz constant, at 80 digits, with an INDEPENDENT
code path (no import of the colleague's atoms.py)."""
import json, itertools
from mpmath import mp, mpf, sqrt, cos, sin, atan2, pi
mp.dps = 80

D = json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N = 17
L = mpf(D['L'])
X = [mpf(s['x']) for s in D['squares']]
Y = [mpf(s['y']) for s in D['squares']]
C = [mpf(s['cos']) for s in D['squares']]
S = [mpf(s['sin']) for s in D['squares']]
TH= [mpf(s['theta']) for s in D['squares']]

print('=== 0. consistency of the stored data ===')
print('max |cos^2+sin^2-1|      = %s' % mp.nstr(max(abs(C[i]**2+S[i]**2-1) for i in range(N)), 5))
print('max |cos-cos(theta)|     = %s' % mp.nstr(max(abs(C[i]-cos(TH[i])) for i in range(N)), 5))
print('max |sin-sin(theta)|     = %s' % mp.nstr(max(abs(S[i]-sin(TH[i])) for i in range(N)), 5))

EK = [(1,1),(-1,1),(-1,-1),(1,-1)]
def rel(q,k):
    e1,e2 = EK[k]
    return ((e1*C[q]-e2*S[q])/2, (e1*S[q]+e2*C[q])/2)
def vert(q,k):
    r = rel(q,k); return (X[q]+r[0], Y[q]+r[1])
def normal(o,m):
    c,s = C[o],S[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pg(o,m,q,k):
    n = normal(o,m); P = vert(q,k)
    return n[0]*(P[0]-X[o]) + n[1]*(P[1]-Y[o]) - mpf(1)/2
def branchmin(o,m,q):
    return min(pg(o,m,q,k) for k in range(4))

TOL = mpf(10)**-40
print()
print('=== 1. walls ===')
wv = {}
for q in range(N):
    for k in range(4):
        P = vert(q,k)
        wv[('x>=0',q,k)] = P[0]; wv[('y>=0',q,k)] = P[1]
        wv[('x<=L',q,k)] = L-P[0]; wv[('y<=L',q,k)] = L-P[1]
print('min wall value          = %s' % mp.nstr(min(wv.values()), 10))
tightw = sorted(k for k,v in wv.items() if abs(v) < TOL)
print('tight wall atoms (<1e-40)  = %d' % len(tightw))
print('tight wall atoms NOT sq 9  = %d' % len([k for k in tightw if k[1]!=9]))
nz = sorted(abs(v) for v in wv.values() if abs(v) >= TOL)
print('smallest NONZERO wall slack= %s' % mp.nstr(nz[0], 10))
print('tight wall atoms of sq 9   : %s' % [k for k in tightw if k[1]==9])
sq9walls = sorted(set(k[0] for k in tightw if k[1]==9))
print('which walls does sq9 touch : %s' % sq9walls)

print()
print('=== 2. pairs: contacts, tight branches, non-tight-branch margin m\' ===')
contacts = {}; allbest = []
worst_nontight = None   # min over contact pairs, over NON-tight branches, of -branchmin
for i,j in itertools.combinations(range(N),2):
    tight = []; best = None; vals = {}
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G = branchmin(o,m,q); vals[(o,m,q)] = G
            if best is None or G > best: best = G
            if abs(G) < TOL: tight.append((o,m,q))
    allbest.append((best,i,j))
    if abs(best) < TOL:
        contacts[(i,j)] = tight
        for br,G in vals.items():
            if abs(G) >= TOL:
                fail = -G
                assert fail > 0, (i,j,br,G)
                if worst_nontight is None or fail < worst_nontight[0]:
                    worst_nontight = (fail,(i,j),br)
allbest.sort()
print('number of contact pairs  = %d' % len(contacts))
print('min pair separation      = %s' % mp.nstr(allbest[0][0], 10))
print('5 smallest NON-contact pair gaps: %s' %
      [(mp.nstr(b,8),i,j) for b,i,j in allbest if b > TOL][:5])
print("m' (worst non-tight branch of a CONTACT pair) = %s  at pair %s branch %s"
      % (mp.nstr(worst_nontight[0],12), worst_nontight[1], worst_nontight[2]))
# the same restricted to pairs NOT involving square 9 (what N17 actually needs)
w9 = None
for (i,j),tb in contacts.items():
    if 9 in (i,j): continue
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G = branchmin(o,m,q)
            if abs(G) >= TOL:
                if w9 is None or -G < w9[0]: w9 = (-G,(i,j),(o,m,q))
print("m' restricted to pairs without square 9       = %s  at pair %s branch %s"
      % (mp.nstr(w9[0],12), w9[1], w9[2]))
print()
print('contact pairs and tight branches:')
for (i,j),t in sorted(contacts.items()):
    print('   %2d-%-2d  %d tight: %s' % (i,j,len(t),t))
nk = [p for p in sorted(contacts) if 9 not in p]
prod = 1
for p in nk: prod *= len(contacts[p])
print('pairs kept (no square 9) = %d ; branch selections = %d' % (len(nk), prod))
prodall = 1
for p in sorted(contacts): prodall *= len(contacts[p])
print('all pairs = %d ; branch selections = %d' % (len(contacts), prodall))

print()
print('=== 3. diam and Lip ===')
dmax = max(sqrt((X[i]-X[j])**2+(Y[i]-Y[j])**2) for i,j in itertools.combinations(range(N),2))
print('max centre-centre distance (all 17)   = %s' % mp.nstr(dmax,12))
dmax9 = max(sqrt((X[i]-X[j])**2+(Y[i]-Y[j])**2)
            for i,j in itertools.combinations([k for k in range(N) if k!=9],2))
print('max centre-centre distance (no sq 9)  = %s' % mp.nstr(dmax9,12))
# but the relevant |d| in the gradient is |P_{q,k} - a_o|, NOT |a_q - a_o|
dPmax = max(sqrt((vert(q,k)[0]-X[o])**2+(vert(q,k)[1]-Y[o])**2)
            for o in range(N) for q in range(N) if q!=o for k in range(4))
print('max |P_{q,k} - a_o| over all o,q,k    = %s   <-- the true dt_o coefficient' % mp.nstr(dPmax,12))
dPmax9 = max(sqrt((vert(q,k)[0]-X[o])**2+(vert(q,k)[1]-Y[o])**2)
            for o in range(N) if o!=9 for q in range(N) if q!=o and q!=9 for k in range(4))
print('max |P_{q,k} - a_o|, squares != 9     = %s' % mp.nstr(dPmax9,12))
s2 = sqrt(2)
print('report Lip = 2*sqrt2+sqrt2+diam       = %s' % mp.nstr(2*s2+s2+dmax,12))
print('report states                          9.440625')
print('true sup of grad 1-norm over the actual tight atoms:')
# compute the exact 1-norm of every tight atom gradient
def wall_grad_1norm(q,k,w):
    r = rel(q,k)
    # |d/da|_1 = 1 ; |d/dL| = 1 for the far walls ; |d/dt| = |r_x| or |r_y|
    dt = abs(r[1]) if w in ('x>=0','x<=L') else abs(r[0])
    return 1 + dt + (1 if w in ('x<=L','y<=L') else 0)
def pair_grad_1norm(o,m,q,k):
    n = normal(o,m); P = vert(q,k); r = rel(q,k)
    Jr = (-r[1], r[0]); Jn = (-n[1], n[0])
    d = (P[0]-X[o], P[1]-Y[o])
    return (abs(n[0])+abs(n[1]))*2 + abs(n[0]*Jr[0]+n[1]*Jr[1]) + abs(Jn[0]*d[0]+Jn[1]*d[1])
mw = max(wall_grad_1norm(q,k,w) for (w,q,k) in tightw)
mp_ = mpf(0); arg=None
for (i,j),tb in contacts.items():
    for (o,m,q) in tb:
        for k in range(4):
            if abs(pg(o,m,q,k)) < TOL:
                v = pair_grad_1norm(o,m,q,k)
                if v > mp_: mp_, arg = v, (o,m,q,k)
print('   max 1-norm over tight WALL atoms      = %s' % mp.nstr(mw,12))
print('   max 1-norm over tight PAIR atoms      = %s  at %s' % (mp.nstr(mp_,12), arg))
print('   => sup over ALL atoms of the 8 branches of every contact pair:')
mpall = mpf(0); arg2=None
for (i,j),tb in contacts.items():
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            for k in range(4):
                v = pair_grad_1norm(o,m,q,k)
                if v > mpall: mpall, arg2 = v, (o,m,q,k)
print('       = %s at %s' % (mp.nstr(mpall,12), arg2))
mpglobal = mpf(0); arg3=None
for o in range(N):
    for q in range(N):
        if q==o: continue
        for m in range(4):
            for k in range(4):
                v = pair_grad_1norm(o,m,q,k)
                if v > mpglobal: mpglobal, arg3 = v, (o,m,q,k)
print('   sup over ALL pairs/branches/vertices  = %s at %s' % (mp.nstr(mpglobal,12), arg3))

print()
print('=== 4. tilts ===')
tl = []
for i in range(N):
    t = TH[i] % (pi/2)
    tl.append(min(t, pi/2-t))
print('tilts (deg): %s' % sorted(mp.nstr(t*180/pi,8) for t in tl))
wmax = max(abs(C[i])+abs(S[i]) for i in range(N))
print('max_i w(theta_i) = %s ; 5/wmax = %s ; U = %s'
      % (mp.nstr(wmax,12), mp.nstr(5/wmax,12), mp.nstr(L,12)))
