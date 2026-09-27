import sys, json, time; sys.path.insert(0,'code')
import numpy as np
from passes import to_X, match, side, BAS, U
from band import relax, band_E, interp, band_fg, N3
bas=json.load(open(BAS))
def get(l,v=0):
    c=sorted([b for b in bas if abs(b['L']-l)<2e-6], key=lambda b:b['L']); return to_X(c[min(v,len(c)-1)]['sq'])
A=get(4.678926); B0=get(4.675530); cost,B=match(A,B0)
K=32; lam=max(side(A),side(B))+0.15
from c_core import efg
g=np.empty(51)
print('E(A) at lam', efg(A,17,lam,0,1.0,g), 'E(B)', efg(B,17,lam,0,1.0,g), 'side A,B', side(A)-U, side(B)-U)
Z=interp(A,B,K)
G=np.empty_like(Z)
for mu in (1e4,1e6,1e8,1e10):
    t0=time.time(); Z,f=relax(Z,K,lam,mu,A,B,maxiter=6000); e=band_E(Z,K,lam,A,B,8)
    print('mu %.0e f %.6e maxE %.3e time %.1f' % (mu,f,e,time.time()-t0))
from nlp import pair_gaps
ims=[A]+[Z[k*N3:(k+1)*N3] for k in range(K-1)]+[B]
worst=(0,None)
for k in range(K):
    for s in np.linspace(0,1,33):
        P=(1-s)*ims[k]+s*ims[k+1]
        e=efg(P,17,lam,0,1.0,g)
        if e>worst[0]: worst=(e,(k,s))
print('worst E %.3e at segment %s' % worst)
k,s=worst[1]; P=(1-s)*ims[k]+s*ims[k+1]
Gp=pair_gaps(P); i,j=np.unravel_index(np.argmin(Gp),Gp.shape); print('pair',i,j,'gap',Gp[i,j],'angles deg',np.degrees(P[34+i]),np.degrees(P[34+j]))
for s2 in np.linspace(0,1,9):
    P2=(1-s2)*ims[k]+s2*ims[k+1]; print('  s=%.3f gap %.3e'%(s2,pair_gaps(P2)[i,j]))
print('segment length', np.linalg.norm(ims[k+1]-ims[k]), 'dtheta i,j deg', np.degrees(ims[k+1][34+i]-ims[k][34+i]), np.degrees(ims[k+1][34+j]-ims[k][34+j]))
