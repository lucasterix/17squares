"""Search small ADMISSIBLE packings for a counterexample to T2 AS LITERALLY STATED:
a branch system B (not required to separate) whose vanishing atoms carry a stress
with TRUE trace < 1/2.

Configurations: kxk axis-parallel grids in [0,k]^2 (every stacked pair has a
non-separating branch with two vanishing atoms -- the 'vertex on a non-separating
edge-line extension' case the spawner prompt warns about), and the classical
n=5 optimum in [0,2+1/sqrt2]^2.
"""
import itertools, numpy as np
from scipy.optimize import linprog
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]
def make(cfg):
    """cfg = list of (x,y,theta), plus L"""
    return cfg
def build(cfg, L, TOL=1e-12):
    n=len(cfg); NV=3*n+1; iL=3*n
    c=[np.cos(t) for _,_,t in cfg]; s=[np.sin(t) for _,_,t in cfg]
    X=[p[0] for p in cfg]; Y=[p[1] for p in cfg]
    def rel(q,k):
        e1,e2=EK[k]; return ((e1*c[q]-e2*s[q])/2,(e1*s[q]+e2*c[q])/2)
    def vert(q,k):
        r=rel(q,k); return (X[q]+r[0],Y[q]+r[1])
    def nrm(o,m):
        return [(c[o],s[o]),(-s[o],c[o]),(-c[o],-s[o]),(s[o],-c[o])][m]
    def pg(o,m,q,k):
        nn=nrm(o,m); P=vert(q,k); return nn[0]*(P[0]-X[o])+nn[1]*(P[1]-Y[o])-0.5
    def pgrad(o,m,q,k):
        g=np.zeros(NV); nn=nrm(o,m); P=vert(q,k); r=rel(q,k)
        g[3*q]+=nn[0]; g[3*q+1]+=nn[1]; g[3*o]-=nn[0]; g[3*o+1]-=nn[1]
        g[3*q+2]+=nn[0]*(-r[1])+nn[1]*r[0]
        d=(P[0]-X[o],P[1]-Y[o]); g[3*o+2]+=-nn[1]*d[0]+nn[0]*d[1]
        return g
    def ptrace(o,m,q,k):
        nn=nrm(o,m); P=vert(q,k); r=rel(q,k); d=(P[0]-X[o],P[1]-Y[o])
        return (-nn[0]*d[0]-nn[1]*d[1]) + (-nn[0]*r[0]-nn[1]*r[1])
    # admissibility
    adm=True
    for q in range(n):
        for k in range(4):
            P=vert(q,k)
            if min(P[0],P[1],L-P[0],L-P[1]) < -TOL: adm=False
    for i,j in itertools.combinations(range(n),2):
        best=max(min(pg(o,m,q,k) for k in range(4))
                 for (o,q) in ((i,j),(j,i)) for m in range(4))
        if best < -TOL: adm=False
    W=[]; Wtr=[]
    for q in range(n):
        for k in range(4):
            P=vert(q,k); r=rel(q,k)
            for w,v in (('x>=0',P[0]),('y>=0',P[1]),('x<=L',L-P[0]),('y<=L',L-P[1])):
                if abs(v)<TOL:
                    g=np.zeros(NV)
                    if w=='x>=0': g[3*q]=1; g[3*q+2]=-r[1]
                    elif w=='y>=0': g[3*q+1]=1; g[3*q+2]=r[0]
                    elif w=='x<=L': g[3*q]=-1; g[3*q+2]=r[1]; g[iL]=1
                    else: g[3*q+1]=-1; g[3*q+2]=-r[0]; g[iL]=1
                    W.append(g); Wtr.append({'x>=0':-r[0],'y>=0':-r[1],'x<=L':r[0],'y<=L':r[1]}[w])
    opts={}
    for i,j in itertools.combinations(range(n),2):
        best=max(min(pg(o,m,q,k) for k in range(4))
                 for (o,q) in ((i,j),(j,i)) for m in range(4))
        if abs(best)>TOL: continue      # not a contact pair
        lst=[]
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                van=[k for k in range(4) if abs(pg(o,m,q,k))<TOL]
                if van:
                    sep = min(pg(o,m,q,k) for k in range(4)) > -TOL
                    lst.append(((o,m,q), sep,
                                [pgrad(o,m,q,k) for k in van],
                                [ptrace(o,m,q,k) for k in van]))
        if lst: opts[(i,j)]=lst
    return adm, NV, iL, np.array(W), np.array(Wtr), opts

def scan(name, cfg, L, maxcombo=200000):
    adm,NV,iL,W,Wtr,opts = build(cfg,L)
    print('--- %s : admissible=%s ; contact pairs with vanishing atoms=%d ; '
          'branch options per pair=%s' % (name, adm, len(opts), [len(v) for v in opts.values()]))
    if not adm: return
    eL=np.zeros(NV); eL[iL]=1.0
    keys=sorted(opts)
    combos=list(itertools.product(*[range(len(opts[p])) for p in keys]))
    if len(combos)>maxcombo:
        combos=combos[:maxcombo]
    worst=(np.inf,None); nfeas=0; nviol=0
    for cb in combos:
        rows=[W]; tr=[Wtr]; nonsep=False
        for p,bi in zip(keys,cb):
            br,sep,gs,ts = opts[p][bi]
            if not sep: nonsep=True
            rows.append(np.array(gs)); tr.append(np.array(ts))
        G=np.vstack(rows); ct=np.concatenate(tr)
        r=linprog(c=ct, A_eq=G.T, b_eq=eL, bounds=[(0,None)]*G.shape[0], method='highs')
        if not r.success: continue
        nfeas+=1
        if r.fun < worst[0]: worst=(r.fun, cb, nonsep)
        if r.fun < 0.5-1e-9:
            nviol+=1
            if nviol<=3:
                print('    *** T2 VIOLATED: trace = %.9f  combo=%s  uses a non-separating branch: %s'
                      %(r.fun,cb,nonsep))
    print('    branch systems tried=%d  with a stress=%d  min TRUE trace=%.9f (combo %s, non-sep used: %s)'
          %(len(combos),nfeas,worst[0],worst[1],worst[2]))
    print('    T2 (trace >= 1/2) violated in %d of the %d feasible systems'%(nviol,nfeas))

# 2x2 grid in [0,2]^2
cfg=[(0.5,0.5,0.0),(1.5,0.5,0.0),(0.5,1.5,0.0),(1.5,1.5,0.0)]
scan('2x2 grid in [0,2]^2', cfg, 2.0)
# 3x3 grid in [0,3]^2
cfg=[(i+0.5,j+0.5,0.0) for i in range(3) for j in range(3)]
scan('3x3 grid in [0,3]^2', cfg, 3.0, maxcombo=40000)
# n=1 in [0,1]^2
scan('1 square in [0,1]^2', [(0.5,0.5,0.0)], 1.0)
# classical n=5 optimum: 4 corner squares + 1 at 45 degrees
a=2+1/np.sqrt(2)
cfg=[(0.5,0.5,0.0),(a-0.5,0.5,0.0),(0.5,a-0.5,0.0),(a-0.5,a-0.5,0.0),(a/2,a/2,np.pi/4)]
scan('classical n=5 optimum', cfg, a)
