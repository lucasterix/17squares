"""HEADROOM EXPERIMENT.  How much could the LP value possibly drop if the corner 1-capacity radius
were LARGER than the true rho_2 = 0.8729?  (radii beyond 0.8729 are NOT provable -- this run only
measures the ceiling of the whole corner-cut idea.)  Also: edge cuts with kappa=2 at larger radii."""
import numpy as np, sys
from scipy.sparse import csr_matrix, hstack
from scipy.optimize import linprog
exec(open('diag.py').read().split("if __name__")[0])
L=float(sys.argv[1]); M=int(sys.argv[2]); K=int(sys.argv[3])
P,A,meta=build(L,M,K); nP=A.shape[1]; m=A.shape[0]
base=linprog(c=np.ones(nP),A_ub=-A,b_ub=-np.ones(m),bounds=[(0,None)]*nP,method='highs')
print(f"L={L} pts={nP} placements={m}   point LP = {base.fun:.5f}",flush=True)
def colsfor(cent,rad):
    out=[]
    for q in cent:
        sel=np.flatnonzero(np.hypot(P[:,0]-q[0],P[:,1]-q[1])<=rad)
        if len(sel)==0: continue
        out.append(csr_matrix(np.asarray((A[:,sel].sum(axis=1)>0).astype(float))))
    return out
corners=[(0,0),(0,L),(L,0),(L,L)]
for rad in [0.85,0.8729,1.0,1.2,1.5,2.0]:
    cc=colsfor(corners,rad)
    A2=hstack([A]+cc).tocsr(); c2=np.concatenate([np.ones(nP),np.ones(len(cc))])
    r=linprog(c=c2,A_ub=-A2,b_ub=-np.ones(m),bounds=[(0,None)]*A2.shape[1],method='highs')
    print(f"  corner kappa=1 at radius {rad:5.3f}  ->  LP = {r.fun:.5f}   (drop {base.fun-r.fun:+.5f})",flush=True)
ecent=[(x,0.0) for x in np.arange(0.3,L,0.3)]+[(x,L) for x in np.arange(0.3,L,0.3)]+\
      [(0.0,x) for x in np.arange(0.3,L,0.3)]+[(L,x) for x in np.arange(0.3,L,0.3)]
for rad in [0.2929,0.469,0.7,1.0]:
    ec=colsfor(ecent,rad)
    A3=hstack([A]+ec).tocsr(); c3=np.concatenate([np.ones(nP),2*np.ones(len(ec))])
    r=linprog(c=c3,A_ub=-A3,b_ub=-np.ones(m),bounds=[(0,None)]*A3.shape[1],method='highs')
    print(f"  edge   kappa=2 at radius {rad:5.3f}  ->  LP = {r.fun:.5f}   (drop {base.fun-r.fun:+.5f})",flush=True)
