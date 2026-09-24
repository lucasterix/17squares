"""One changed-model LP, discovery only. No automatic rerun or escalation."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import hypot
import json, time
import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
base = HERE.parent/'joint-model-20260924'
D = json.loads((HERE.parent/'spatial-structure-20260924/inputs/e1v.json').read_text())
old = json.loads((base/'SELECTED_ROWS.json').read_text())
rows = [list(map(F, r)) for r in old['rows']]
rhs = list(map(F, old['rhs']))
tags = old['tags'][:]
P = [(F(o['x']), F(o['y'])) for o in D['squares']]
U = [(F(o['cos']), F(o['sin'])) for o in D['squares']]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def J(a): return -a[1],a[0]
def minus(a,b): return tuple(x-y for x,y in zip(a,b))
def support(u,n): return (abs(dot(u,n))+abs(dot(J(u),n)))/2
for i in range(17):
    for j in range(17):
        if i == j: continue
        d = minus(P[j],P[i]); u,v=U[i],J(U[i])
        X,Y=dot(d,u),dot(d,v)
        dx=X-min(max(X,-F(1,2)),F(1,2));dy=Y-min(max(Y,-F(1,2)),F(1,2))
        a,b=float(dx*u[0]+dy*v[0]),float(dx*u[1]+dy*v[1])
        if abs(b)<1e-18:
            n=(F(1 if a>0 else -1),F(0))
        else:
            q=F(b/(hypot(a,b)+a)).limit_denominator(10**7)
            n=((1-q*q)/(1+q*q),2*q/(1+q*q))
        normals=[n]+[tuple(e*x for x in t) for t in (u,v) for e in (-1,1)]
        n=max(normals,key=lambda n:dot(n,d)-support(u,n)-F(1,2))
        bound=support(u,n)+F(1,2)
        assert dot(n,n)==1 and dot(n,d)>=bound,(i,j)
        r=[F(0)]*35
        for k in (0,1): r[2*j+k]+=n[k];r[2*i+k]-=n[k]
        rows.append(r);rhs.append(bound);tags.append(['square_disk',i,j])
cost=np.zeros(35);cost[-1]=1
t=time.monotonic()
sol=linprog(cost,A_ub=-np.array(rows,dtype=float),b_ub=-np.array(rhs,dtype=float),
            bounds=[(None,None)]*35,method='highs',options={'time_limit':10})
result={'status':int(sol.status),'message':sol.message,'seconds':time.monotonic()-t,
        'rows':len(rows),'scope':'One fixed-support LP; failure is not a packing exclusion.'}
if sol.success:
    v=[F(round(float(x)*10**10),10**10) for x in sol.x]
    assert all(dot(r,v)>0 for r in rows)
    scale=max([F(1)]+[b/dot(r,v) for r,b in zip(rows,rhs)])+F(1,10**11)
    v=[x*scale for x in v]
    assert all(dot(r,v)>=b for r,b in zip(rows,rhs))
    result.update({'float_L':float(sol.fun),'repaired_L':str(v[-1]),'below_4_6755':v[-1]<F(9351,2000)})
    if v[-1]<F(9351,2000):
        witness={'L':str(v[-1]),'near_indices':D.get('near_indices',[1,2,6,9,10,11,12,14,15,16]),
                 'sigma':'3937/4000','squares':[dict(o,x=str(v[2*i]),y=str(v[2*i+1])) for i,o in enumerate(D['squares'])],
                 'note':'Necessary-model witness only; full square packing is NOT asserted.'}
        (HERE/'RELAXATION_WITNESS.json').write_text(json.dumps(witness,indent=2)+'\n')
        (HERE/'SELECTED_ROWS.json').write_text(json.dumps({'rows':[[str(x) for x in r] for r in rows],'rhs':list(map(str,rhs)),'tags':tags},indent=2)+'\n')
(HERE/'DISCOVERY_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
