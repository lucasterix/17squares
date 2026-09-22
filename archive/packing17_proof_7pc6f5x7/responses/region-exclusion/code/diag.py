"""DECISIVE DIAGNOSTIC.  Solve the pure-point LP at side L, take its optimal dual (a fractional
packing mu supported on the placement grid), and test every capacity cut in a large catalogue:
a cut R helps iff   mu(hit R) > kappa(R).   kappa(R) is a RIGOROUS upper bound built from
L0 (centre separation >= 1), L2 (m points pairwise >=1 in a disc of radius rho need
rho >= 1/(2 sin(pi/m)) for m<=6, rho>=1 for m>=7), the strip bound, and T1' (corner radius 0.85)."""
import numpy as np, sys, time
from scipy.sparse import csr_matrix
from scipy.optimize import linprog
SQ2=np.sqrt(2.0)

def kappa_disc(q,rho,L,rcorner=0.85):
    """rigorous upper bound on the number of interior-disjoint unit squares in [0,L]^2 meeting
       D(q,rho) cap [0,L]^2."""
    # T1' : corner
    for v in [(0,0),(0,L),(L,0),(L,L)]:
        if np.hypot(q[0]-v[0],q[1]-v[1])+rho <= rcorner:   # D(q,rho) subset D(v,rcorner)
            return 1
    R=rho+SQ2/2
    xl=max(0.5,q[0]-R); xh=min(L-0.5,q[0]+R); yl=max(0.5,q[1]-R); yh=min(L-0.5,q[1]+R)
    if xh<xl or yh<yl: return 0
    W=xh-xl; H=yh-yl
    best=10**6
    # strip bounds (both orientations)
    for (a,b) in ((W,H),(H,W)):
        if b<1: best=min(best,int(np.floor(a/np.sqrt(1-b*b)))+1)
    # disc bound: enclosing radius
    rr=min(R,0.5*np.hypot(W,H))
    if rr<0.5: best=min(best,1)
    else:
        for m in range(2,7):
            need = 0.5 if m==2 else 1/(2*np.sin(np.pi/m))
            if rr<need: best=min(best,m-1); break
    return best

def build(L,M,K):
    h=L/M; xs=(np.arange(M)+0.5)*h
    P=np.array([(x,y) for x in xs for y in xs])
    rows=[];cols=[];nrow=0; meta=[]
    for t in (np.arange(K)+0.5)*(np.pi/2)/K:
        w=np.cos(t)+np.sin(t); lo=w/2; hi=L-w/2
        n=max(2,int(np.ceil((hi-lo)/h))+1); g=np.linspace(lo,hi,n)
        C=np.array([(x,y) for x in g for y in g])
        u=np.array([np.cos(t),np.sin(t)]); v=np.array([-np.sin(t),np.cos(t)])
        for c in C:
            d=P-c; idx=np.flatnonzero((np.abs(d@u)<0.5)&(np.abs(d@v)<0.5))
            rows.append(np.full(len(idx),nrow)); cols.append(idx); nrow+=1; meta.append((c[0],c[1],t))
    A=csr_matrix((np.ones(sum(len(r) for r in rows)),(np.concatenate(rows),np.concatenate(cols))),
                 shape=(nrow,len(P)))
    return P,A,np.array(meta)

if __name__=='__main__':
    L=float(sys.argv[1]); M=int(sys.argv[2]); K=int(sys.argv[3])
    P,A,meta=build(L,M,K); nP=A.shape[1]; m=A.shape[0]
    print(f"L={L} pts={nP} placements={m} nnz={A.nnz}",flush=True)
    res=linprog(c=np.ones(nP),A_ub=-A,b_ub=-np.ones(m),bounds=[(0,None)]*nP,method='highs')
    lam=-res.ineqlin.marginals               # dual >= 0 ; sum lam = LP value
    print(f"point-LP value nu_grid = {res.fun:.5f}   sum(dual) = {lam.sum():.5f}",flush=True)
    AT=A.T.tocsr()
    # mu(hit R) for R=D(q,rho): placements j whose interior contains some grid point of S_R
    best=[]
    step=L/24
    qs=[(x,y) for x in np.arange(0,L+1e-9,step) for y in np.arange(0,L+1e-9,step)]
    for rho in [0.15,0.25,0.35,0.45,0.60,0.75,0.85,1.0,1.25,1.5]:
        worst=-1e9; arg=None
        for q in qs:
            k=kappa_disc(q,rho,L)
            if k<=0: continue
            sel=np.flatnonzero(np.hypot(P[:,0]-q[0],P[:,1]-q[1])<=rho)
            if len(sel)==0: continue
            hit=(A[:,sel].sum(axis=1)>0)
            mu=float(lam[np.asarray(hit).ravel()].sum())
            g=mu-k
            if g>worst: worst=g; arg=(q,k,mu)
        print(f"  rho={rho:5.2f}:  max over centres of [mu(hit R) - kappa(R)] = {worst:+.4f}   "
              f"at q={np.round(arg[0],3)} kappa={arg[1]} mu={arg[2]:.4f}",flush=True)
        best.append((worst,rho,arg))
    w,rho,arg=max(best)
    print(f"BEST CUT over the whole catalogue: gain {w:+.4f} (rho={rho}, q={np.round(arg[0],3)}, kappa={arg[1]}, mu={arg[2]:.4f})")
    print("gain <= 0 everywhere  =>  NO cut in this catalogue improves the LP at this L/grid.")
