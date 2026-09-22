import pickle, numpy as np, itertools, ast, sys, scipy.linalg as sla
from scipy.optimize import linprog
d=pickle.load(open('cons.pkl','rb'))
WC=d['WC']; PB={ast.literal_eval(k):v for k,v in d['PB'].items()}
NV=52; iL=51; pairs=sorted(PB.keys())
WL=[l for (l,_,_) in WC]; WG=np.array([g for (_,g,_) in WC]); WH=[h for (_,_,h) in WC]
PBl={p:[(b,[l for (l,_,_) in lst],np.array([g for (_,g,_) in lst]),[h for (_,_,h) in lst]) for b,lst in PB[p]] for p in pairs}
def build(combo):
    labs=list(WL); rows=[WG]; hess=list(WH)
    for p,ci in zip(pairs,combo):
        b,ls,gs,hs=PBl[p][ci]; labs+=ls; rows.append(gs); hess+=hs
    return labs,np.vstack(rows),hess
def maxsupp(A):
    m=len(A); nvar=2*m
    c=np.zeros(nvar); c[m:]=-1.0
    Aeq=np.zeros((NV,nvar)); Aeq[:,:m]=A.T
    beq=np.zeros(NV); beq[iL]=1.0
    Aub=np.zeros((m,nvar))
    for i in range(m): Aub[i,m+i]=1.0; Aub[i,i]=-1.0
    r=linprog(c,A_ub=Aub,b_ub=np.zeros(m),A_eq=Aeq,b_eq=beq,bounds=[(0,None)]*m+[(0,1)]*m,method='highs')
    return (r.x[:m] if r.status==0 else None)
fails=[]; stats=[]
TOL=1e-9
for idx,combo in enumerate(itertools.product(*[range(len(PBl[p])) for p in pairs])):
    labs,A,H=build(combo)
    lam=maxsupp(A)
    if lam is None: fails.append((combo,'no stress')); continue
    res=A.T@lam; res[iL]-=1.0
    if abs(res).max()>1e-9: fails.append((combo,'residual %.2e'%abs(res).max())); continue
    S=[i for i in range(len(A)) if lam[i]>TOL]
    Nn=[i for i in range(len(A)) if i not in S]
    Hl=np.zeros((NV,NV))
    for k,hk in enumerate(H):
        if lam[k]<=0: continue
        for (i,j),v in hk.items(): Hl[i,j]+=lam[k]*v
    Hl=(Hl+Hl.T)/2
    Z=sla.null_space(A[S],rcond=1e-10)
    Q=Z.T@Hl@Z; M=A[Nn]@Z
    w,v=np.linalg.eigh(Q)
    pos=[i for i in range(len(w)) if w[i]>1e-8]
    maxQ=0.0; worstp=None
    for i in pos:
        pv=v[:,i]
        r1=linprog(-pv,A_ub=-M,b_ub=np.zeros(len(M)),bounds=[(-1,1)]*Z.shape[1],method='highs')
        r2=linprog( pv,A_ub=-M,b_ub=np.zeros(len(M)),bounds=[(-1,1)]*Z.shape[1],method='highs')
        mx=max(abs(r1.fun),abs(r2.fun)); maxQ=max(maxQ,w[i]*mx*mx)
        if worstp is None or mx>worstp: worstp=mx
    # cusp pairs among unstressed tight rows on the kernel
    cusp=[]
    for a in range(len(M)):
        for b2 in range(a+1,len(M)):
            if np.linalg.norm(M[a]+M[b2])<1e-9 and np.linalg.norm(M[a])>1e-9: cusp.append((a,b2))
    Pspan=np.array([M[a] for a,b2 in cusp]) if cusp else np.zeros((0,Z.shape[1]))
    ok_cusp=True
    if len(pos)>0:
        if len(cusp)==0: ok_cusp=False
        else:
            Pp=Pspan.T@np.linalg.pinv(Pspan.T)   # projector onto span of cusp rows
            for i in pos:
                if np.linalg.norm(v[:,i]-Pp@v[:,i])>1e-7: ok_cusp=False
    stats.append((idx,combo,len(S),lam[S].min(),lam.sum(),Z.shape[1],len(pos),(w[pos].max() if pos else 0.0),maxQ,len(cusp),ok_cusp))
    if maxQ>1e-12 or not ok_cusp: fails.append((combo,'maxQ=%.3e ok_cusp=%s'%(maxQ,ok_cusp)))
    if (idx+1)%400==0:
        print(idx+1,"done; fails so far",len(fails)); sys.stdout.flush()
print("=== SWEEP COMPLETE ===")
print("branch selections:",len(stats)+sum(1 for f in fails if f[1]=='no stress'))
print("failures:",len(fails))
for f in fails[:20]: print("  FAIL",f)
import numpy as np
arr=np.array([[s[2],s[3],s[4],s[5],s[6],s[7],s[8],s[9],1.0*s[10]] for s in stats])
print("support size: min %d max %d"%(arr[:,0].min(),arr[:,0].max()))
print("min lambda over all branches: %.10f"%arr[:,1].min())
print("sum lambda: min %.6f max %.6f"%(arr[:,2].min(),arr[:,2].max()))
print("kernel dim: min %d max %d"%(arr[:,3].min(),arr[:,3].max()))
print("#positive eigenvalues of Q: min %d max %d"%(arr[:,4].min(),arr[:,4].max()))
print("largest positive eigenvalue of Q over all branches: %.8f"%arr[:,5].max())
print("max of Q over the critical cone, over all branches: %.3e"%arr[:,6].max())
print("#cusp pairs: min %d max %d"%(arr[:,7].min(),arr[:,7].max()))
print("all positive directions cusp-pinned:",bool(arr[:,8].min()>0.5))
pickle.dump(stats,open('sweep.pkl','wb'))
