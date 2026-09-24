# DISCOVERY ONLY: exact tableau simplex (Bland) for max b.w s.t. A w = c, w>=0
from fractions import Fraction as F
def simplex_max(Aeq, c, b):
    # Aeq: m x n (list of lists), c: rhs length m, b: objective length n
    m=len(Aeq); n=len(b)
    rows=[]
    for i in range(m):
        r=list(Aeq[i]); rhs=c[i]
        if rhs<0: r=[-x for x in r]; rhs=-rhs
        rows.append(r+[F(int(k==i)) for k in range(m)]+[rhs])
    N=n+m
    basis=[n+i for i in range(m)]
    def pivot(pr,pc):
        pv=rows[pr][pc]
        rows[pr]=[x/pv for x in rows[pr]]
        for i in range(m):
            if i!=pr and rows[i][pc]!=0:
                f=rows[i][pc]
                rows[i]=[a-f*bb for a,bb in zip(rows[i],rows[pr])]
        basis[pr]=pc
    def run(obj,allowed):
        while True:
            # reduced costs: obj_j - sum obj_B * col
            best=None
            for j in allowed:
                if j in basis: continue
                rc=obj[j]-sum(obj[basis[i]]*rows[i][j] for i in range(m))
                if rc>0: best=j;break
            if best is None: return
            pc=best;pr=None;ratio=None
            for i in range(m):
                if rows[i][pc]>0:
                    r=rows[i][-1]/rows[i][pc]
                    if ratio is None or r<ratio or (r==ratio and basis[i]<basis[pr]):
                        ratio=r;pr=i
            if pr is None: raise RuntimeError('unbounded')
            pivot(pr,pc)
    obj1=[F(0)]*n+[F(-1)]*m
    run(obj1,list(range(N)))
    if any(rows[i][-1]!=0 and basis[i]>=n for i in range(m)):
        raise RuntimeError('infeasible')
    # drive out artificial basics at zero
    for i in range(m):
        if basis[i]>=n:
            for j in range(n):
                if rows[i][j]!=0: pivot(i,j);break
    obj2=list(b)+[F(0)]*m
    run(obj2,list(range(n)))
    w=[F(0)]*n
    for i in range(m):
        if basis[i]<n: w[basis[i]]=rows[i][-1]
    return w, sum(bb*ww for bb,ww in zip(b,w))
