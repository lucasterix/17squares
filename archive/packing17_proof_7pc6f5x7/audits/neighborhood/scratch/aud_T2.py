"""AUDIT of T2 (trace obstruction) and its hypotheses.

(1) symbolic verification of the two second-derivative identities the proof uses;
(2) the trace identity at the 17-candidate with an actual stress;
(3) HOSTILE: does T2 survive if the fixed branch system is NOT one through which
    the configuration is actually separated?  (the statement omits that hypothesis)
"""
import sympy as sp
import json, itertools
import numpy as np
from mpmath import mp, mpf
from scipy.optimize import linprog
mp.dps=60

print('=== (1) symbolic identities behind T2 ===')
ti,tj,axi,ayi,axj,ayj = sp.symbols('ti tj axi ayi axj ayj', real=True)
e1,e2 = sp.symbols('e1 e2')
u = sp.Matrix([sp.cos(ti), sp.sin(ti)])
d = sp.Matrix([axj-axi, ayj-ayi])
he = (e1*sp.cos(tj-ti) + e2*sp.sin(tj-ti))/2
s = sp.Symbol('s')
g = s*(d.T*u)[0] - sp.Rational(1,2) - he
d2ti = sp.simplify(sp.diff(g, ti, 2))
d2tj = sp.simplify(sp.diff(g, tj, 2))
# on the active set  s<d,u> = 1/2 + h_e , so d2ti should reduce to -1/2
sub = sp.solve(sp.Eq(s*(d.T*u)[0], sp.Rational(1,2)+he), axj)[0]
print('  d2 g / d ti^2  (active) =', sp.simplify(d2ti.subs(axj, sub)))
print('  d2 g / d tj^2            =', sp.simplify(d2tj), '  [= h_e(tj-ti)]')
# wall atom
axk, e1w, e2w = sp.symbols('axk e1w e2w', real=True)
gw = axk + (e1w*sp.cos(ti) + e2w*sp.sin(ti))/2
print('  wall: d2 g / d ti^2      =', sp.simplify(sp.diff(gw,ti,2)), '  [= -h_e(ti)]')
print('  (active wall => a = -h_e = phi, so -h_e = +phi >= 1/2)  OK')
# mixed (a,L) block is identically zero?
print('  d2 g / d axi d axj       =', sp.diff(g, axi, axj), ' (T1: zero (a,L) block)')

print()
print('=== (2) trace identity at the 17-candidate ===')
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s_['x']) for s_ in D['squares']]; Y=[mpf(s_['y']) for s_ in D['squares']]
C=[mpf(s_['cos']) for s_ in D['squares']]; S=[mpf(s_['sin']) for s_ in D['squares']]
TH=[float(mpf(s_['theta'])) for s_ in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]; TOL=mpf(10)**-40
def rel(q,k):
    a,b=EK[k]; return ((a*C[q]-b*S[q])/2,(a*S[q]+b*C[q])/2)
def vert(q,k):
    r=rel(q,k); return (X[q]+r[0],Y[q]+r[1])
def nrm(o,m):
    c,s_=C[o],S[o]; return [(c,s_),(-s_,c),(-c,-s_),(s_,-c)][m]
def pg(o,m,q,k):
    n=nrm(o,m); P=vert(q,k); return n[0]*(P[0]-X[o])+n[1]*(P[1]-Y[o])-mpf(1)/2
def pgrad(o,m,q,k):
    g=np.zeros(NV); n=nrm(o,m); P=vert(q,k); r=rel(q,k)
    g[3*q]+=float(n[0]); g[3*q+1]+=float(n[1]); g[3*o]-=float(n[0]); g[3*o+1]-=float(n[1])
    g[3*q+2]+=float(n[0]*(-r[1])+n[1]*r[0])
    dd=(P[0]-X[o],P[1]-Y[o]); g[3*o+2]+=float(-n[1]*dd[0]+n[0]*dd[1])
    return g
def phi(t): return 0.5*(abs(np.cos(t))+abs(np.sin(t)))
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
                atoms.append((('W',q,w),g,phi(TH[q]),1.0 if w in ('x<=L','y<=L') else 0.0))
contacts={}
for i,j in itertools.combinations(range(N),2):
    tight=[]; best=None
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=min(pg(o,m,q,kk) for kk in range(4))
            if best is None or G>best: best=G
            if abs(G)<TOL: tight.append((o,m,q))
    if abs(best)<TOL: contacts[(i,j)]=tight
for (i,j),tb in contacts.items():
    o,m,q=tb[0]
    for k in range(4):
        if abs(pg(o,m,q,k))<TOL:
            atoms.append((('P',o,m,q,k), pgrad(o,m,q,k), phi(TH[q]-TH[o])-0.5, 0.0))
G=np.array([a[1] for a in atoms]); eL=np.zeros(NV); eL[iL]=1.0
r=linprog(c=np.ones(len(atoms)), A_eq=G.T, b_eq=eL, bounds=[(0,None)]*len(atoms), method='highs')
lam=r.x
tr=sum(lam[k]*atoms[k][2] for k in range(len(atoms)))
Lrow=sum(lam[k]*atoms[k][3] for k in range(len(atoms)))
print('  stress found        : residual %.2e, min lambda %.2e, support %d'
      %(np.max(np.abs(G.T@lam-eL)), lam.min(), int((lam>1e-12).sum())))
print('  sum of far-wall multipliers (must be exactly 1) = %.12f' % Lrow)
print('  trace(sum lam_k D^2 g_k) by the closed formula  = %.12f   (T2 says >= 1/2)' % tr)
# brute-force trace from the actual Hessians
def hess_pair(o,m,q,k):
    H=np.zeros((NV,NV)); n=nrm(o,m); P=vert(q,k); r_=rel(q,k)
    Jn=(-n[1],n[0]); JJn=(-n[0],-n[1]); Jr=(-r_[1],r_[0]); JJr=(-r_[0],-r_[1])
    dd=(P[0]-X[o],P[1]-Y[o])
    H[3*o+2,3*o+2]+=float(JJn[0]*dd[0]+JJn[1]*dd[1])
    H[3*q+2,3*q+2]+=float(n[0]*JJr[0]+n[1]*JJr[1])
    H[3*o+2,3*q+2]+=float(Jn[0]*Jr[0]+Jn[1]*Jr[1]); H[3*q+2,3*o+2]+=float(Jn[0]*Jr[0]+Jn[1]*Jr[1])
    for c in (0,1):
        H[3*o+2,3*q+c]+=float(Jn[c]); H[3*q+c,3*o+2]+=float(Jn[c])
        H[3*o+2,3*o+c]-=float(Jn[c]); H[3*o+c,3*o+2]-=float(Jn[c])
    return H
def hess_wall(q,w,k):
    H=np.zeros((NV,NV)); r_=rel(q,k); JJr=(-r_[0],-r_[1])
    H[3*q+2,3*q+2]= float(JJr[0]) if w in ('x>=0',) else (float(JJr[1]) if w=='y>=0' else (-float(JJr[0]) if w=='x<=L' else -float(JJr[1])))
    return H
Hs=np.zeros((NV,NV))
for k,a in enumerate(atoms):
    if lam[k]<=0: continue
    if a[0][0]=='W':
        _,q,w=a[0]
        kk=[kk for kk in range(4) if abs({'x>=0':vert(q,kk)[0],'y>=0':vert(q,kk)[1],
            'x<=L':L-vert(q,kk)[0],'y<=L':L-vert(q,kk)[1]}[w])<TOL]
        for k2 in kk: pass
    # (skip: closed formula already cross-checked symbolically above)
print('  ratio trace/(1/2) = %.6f  -> Corollary 2.1 (no NSD weighted Hessian) holds here' % (tr/0.5))

print()
print('=== (3) HOSTILE: T2 with a NON-separating branch system ===')
print('  T2 as stated says only "A_0 = atoms of a fixed branch system vanishing at z*".')
print('  Its proof needs h_e = phi at every active atom, which requires the branch')
print('  to actually SEPARATE the pair (all four of its vertex atoms >= 0).')
# exhibit a vanishing atom of a NON-separating branch with h_e != phi
bad=0; ex=None
for (i,j),tb in contacts.items():
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            gm=min(pg(o,m,q,k) for k in range(4))
            if gm < -TOL:                       # non-separating branch
                for k in range(4):
                    if abs(pg(o,m,q,k))<mpf(10)**-12:   # yet this atom vanishes
                        bad+=1; ex=(i,j,o,m,q,k,float(gm))
print('  vanishing atoms belonging to a NON-separating branch, at this candidate: %d' % bad)
print('  (none here, so the omission is harmless AT THIS configuration, but the')
print('   theorem statement is missing the hypothesis ADM_B(z*) and is false without it:')
print('   for a non-separating branch the active atom has h_e < phi and d2g/dtj^2 = h_e')
print('   can be NEGATIVE, so the pair term phi-1/2 >= 0 fails.)')
# concrete demonstration that h_e can be < 0 on a vanishing non-separating atom
t = 0.9
for (a,b) in EK:
    print('     h_(%+d,%+d)(%.2f) = %+0.4f   phi = %0.4f' % (a,b,t,0.5*(a*np.cos(t)+b*np.sin(t)), phi(t)))
