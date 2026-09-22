"""Grouped-point capacity LP:  does the corner cut (kappa=1 on a quarter-disc of radius rc)
strictly lower the LP value below the pure point LP (= fractional packing number nu*)?
COMPUTED_HEURISTIC (finite placement grid, no shrink margin) -- an optimistic estimate of both
LP values, used to decide whether the mechanism has teeth."""
import numpy as np, sys, time
from scipy.sparse import csr_matrix, hstack
from scipy.optimize import linprog

def build(L, M, K, rc, redge, rint, verbose=True):
    h = L/M
    xs = (np.arange(M)+0.5)*h
    P = np.array([(x,y) for x in xs for y in xs])
    rows=[]; cols=[]; nP=len(P)
    ts = (np.arange(K)+0.5)*(np.pi/2)/K
    nrow=0
    for t in ts:
        w = np.cos(t)+np.sin(t); lo=w/2; hi=L-w/2
        n=max(2,int(np.ceil((hi-lo)/h))+1)
        g=np.linspace(lo,hi,n)
        C=np.array([(x,y) for x in g for y in g])
        u=np.array([np.cos(t),np.sin(t)]); v=np.array([-np.sin(t),np.cos(t)])
        for c in C:
            d=P-c
            ins=(np.abs(d@u)<0.5)&(np.abs(d@v)<0.5)
            idx=np.flatnonzero(ins)
            rows.append(np.full(len(idx),nrow)); cols.append(idx); nrow+=1
    rows=np.concatenate(rows); cols=np.concatenate(cols)
    A=csr_matrix((np.ones(len(rows),dtype=np.float64),(rows,cols)),shape=(nrow,nP))
    if verbose: print(f"  grid {M}x{M} pts={nP} placements={nrow} nnz={A.nnz}",flush=True)
    return P,A,nrow

def group_cols(P,A,centres,rad,L):
    """OR of the point-columns whose points lie within rad of one of `centres`."""
    cols=[]
    for q in centres:
        sel=np.flatnonzero(np.hypot(P[:,0]-q[0],P[:,1]-q[1])<=rad)
        if len(sel)==0: continue
        col=(A[:,sel].sum(axis=1)>0).astype(np.float64)
        cols.append(csr_matrix(np.asarray(col)))
    return cols

def solve(A,costs,tag):
    m,n=A.shape
    res=linprog(c=costs,A_ub=-A,b_ub=-np.ones(m),bounds=[(0,None)]*n,method='highs')
    print(f"  {tag}: LP value = {res.fun:.5f}   status={res.status}",flush=True)
    return res

if __name__=='__main__':
    L=float(sys.argv[1]); M=int(sys.argv[2]); K=int(sys.argv[3])
    rc=0.85; redge=1-np.sqrt(2)/2; rint=1/(2*np.sin(np.pi/5))-np.sqrt(2)/2
    print(f"L={L} rc={rc} redge={redge:.4f} rint={rint:.4f}",flush=True)
    t0=time.time(); P,A,nrow=build(L,M,K,rc,redge,rint)
    nP=A.shape[1]
    # (a) pure points
    solve(A,np.ones(nP),"points only            ")
    # (b) + 4 corner groups kappa=1
    corners=[(0,0),(0,L),(L,0),(L,L)]
    cc=group_cols(P,A,corners,rc,L)
    A2=hstack([A]+cc).tocsr(); c2=np.concatenate([np.ones(nP),np.ones(len(cc))])
    solve(A2,c2,f"points + 4 corner groups(r={rc}, kappa=1)")
    # (c) + edge groups kappa=2 and interior groups kappa=4
    step=0.25
    ecent=[]
    for x in np.arange(step,L,step):
        ecent += [(x,0.0),(x,L),(0.0,x),(L,x)]
    ec=group_cols(P,A,ecent,redge,L)
    icent=[(x,y) for x in np.arange(step,L,step) for y in np.arange(step,L,step)]
    ic=group_cols(P,A,icent,rint,L)
    A3=hstack([A]+cc+ec+ic).tocsr()
    c3=np.concatenate([np.ones(nP),np.ones(len(cc)),2*np.ones(len(ec)),4*np.ones(len(ic))])
    solve(A3,c3,"points + corner + edge(k=2) + interior(k=4)")
    print("  elapsed",round(time.time()-t0,1),"s",flush=True)
