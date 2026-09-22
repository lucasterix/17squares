import sys, numpy as np, itertools, json
sys.path.insert(0,'/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2')
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
from setup import *
from scipy.optimize import linprog
NC=NV-1
TWO=[pr for pr in MULTI if len(VALID[pr])==2]
CORNER=[pr for pr in MULTI if len(VALID[pr])>2]
print("two-branch pairs",len(TWO),"corner pairs",CORNER)

def expand_nonneg(vec, cols):
    """least-squares solve vec = cols @ y ; return y and residual"""
    C=Afull[:,cols]
    y,res,rk,sv=np.linalg.lstsq(C,vec,rcond=None)
    return y, np.abs(C@y-vec).max()

SHARED={}
for pr in TWO:
    b1,b2=VALID[pr]; a1=PAIRATOM[(pr,b1)]; a2=PAIRATOM[(pr,b2)]
    sh=[]
    for a in a1+a2:
        ok=True; info=[]
        for b,cols in ((b1,a1),(b2,a2)):
            if a in cols: info.append((b,'self')); continue
            y,r=expand_nonneg(Afull[:,a],cols)
            info.append((b,y.round(9).tolist(),r))
            if r>1e-9 or y.min()<-1e-9: ok=False
        if ok: sh.append(a)
    SHARED[pr]=sh
    print(f"pair {pr}: shared atoms {[rows[a][0] for a in sh]}")

def cols_for(corner_branch, pr_shared):
    c=list(COMMON)
    for pr in TWO: c+=pr_shared[pr]
    c+=PAIRATOM[(CORNER[0],corner_branch)]
    return sorted(set(c))

TARGETS=[('L',None,None)]+[('a',j,s) for j in range(17) if j!=9 for s in (1,-1)]
def solve(atoms,tg):
    kind,j,s=tg
    if kind=='L': A=Afull[:,atoms]; b=np.zeros(NV); b[IL]=1.0
    else: A=Afull[:NC,atoms]; b=np.zeros(NC); b[3*j+2]=-s
    return linprog(np.ones(len(atoms)),A_eq=A,b_eq=b,bounds=[(0,None)]*len(atoms),method='highs')

print()
allok=True
for cb in VALID[CORNER[0]]:
    cols=cols_for(cb,SHARED)
    nf=[]
    sums=[]
    for tg in TARGETS:
        r=solve(cols,tg)
        if r.status!=0: nf.append(tg); allok=False
        else: sums.append((tg,r.x.sum(),int((r.x>1e-9).sum())))
    print(f"corner branch {cb}: cols={len(cols)}  feasible {len(sums)}/{len(TARGETS)}  infeasible {nf}")
# also confirm j=9 stays infeasible
for cb in VALID[CORNER[0]]:
    cols=cols_for(cb,SHARED)
    for s in (1,-1):
        r=solve(cols,('a',9,s))
        assert r.status!=0, "REGRESSION FAILURE: square 9 angle certificate feasible -> square 9 frozen"
print("regression OK: no angle certificate for square 9 (square 9 rotates)")
print("ALL FEASIBLE" if allok else "SOME INFEASIBLE")
json.dump({str(k):v for k,v in SHARED.items()}, open('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2/shared_atoms.json','w'))
