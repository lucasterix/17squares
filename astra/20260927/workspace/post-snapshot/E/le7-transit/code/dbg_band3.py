import sys, json, time; sys.path.insert(0,'code')
import numpy as np
from passes import to_X, match, side, BAS, U, feasible_band
from band import relax, band_E, interp
bas=json.load(open(BAS))
def get(l,v=0):
    c=sorted([b for b in bas if abs(b['L']-l)<2e-6], key=lambda b:b['L']); return to_X(c[min(v,len(c)-1)]['sq'])
A=get(4.678926); B0=get(4.675530); cost,B=match(A,B0)
K=32; base=max(side(A),side(B)); lam=base+0.15
Z=interp(A,B,K)
for mu in (1e4,1e6,1e8,1e10):
    t0=time.time(); Z,f=relax(Z,K,lam,mu,A,B,maxiter=6000); print('mu %.0e f %.6e sampleE %.3e denseE %.3e t %.1f'%(mu,f,band_E(Z,K,lam,A,B,4),band_E(Z,K,lam,A,B,32),time.time()-t0), flush=True)
for dl in (0.1, 0.05, 0.02, 0.01, 0.005):
    t0=time.time(); Zt,e,ok=feasible_band(Z.copy(),K,base+dl,A,B); print('lam-base %.3f ok %s e %.2e t %.1f'%(dl,ok,e,time.time()-t0), flush=True)
    if ok: Z=Zt
