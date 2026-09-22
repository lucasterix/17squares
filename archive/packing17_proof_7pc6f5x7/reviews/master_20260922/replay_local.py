"""Independent, dependency-free replay of the delivered local certificates.

No solver, flint, NumPy, SymPy, scratchpad imports, or mutation of team files.
Candidate field coordinates come from a source snapshot; gradients and contact
classification are reconstructed here. A common-denominator integer polynomial
kernel checks all 132 saved certificates. Exact conic expansions certify their
applicability to all 1024 reduced branch assignments without repeating them.
"""
import ast
from fractions import Fraction as F
from functools import lru_cache, reduce
from itertools import combinations, product
from math import gcd, lcm, prod
from pathlib import Path
import json
import re
import sys
import time

HERE=Path(__file__).resolve().parent
SNAP=HERE/'snapshot'
sys.path.insert(0,str(SNAP))
source=(SNAP/'root_stress_exact.py').read_text()
tree=ast.parse(source)
stop=next(n.lineno for n in tree.body if isinstance(n,ast.Assign)
          and any(isinstance(t,ast.Name) and t.id=='NV' for t in n.targets))
E={}
exec(compile('\n'.join(source.splitlines()[:stop-1]),'candidate_coordinates','exec'),E)
PT=[int(c) for c in E['PT']]

# This kernel is distinct from the producer's flint implementation.
def canon(co,den=1):
    co=list(co)
    while len(co)>18:
        v=co.pop();k=len(co)-18
        if v:
            for i in range(18):co[k+i]-=v*PT[i]
    co += [0]*(18-len(co))
    if den<0:den=-den;co=[-v for v in co]
    d=reduce(gcd,co,den)
    return tuple(v//d for v in co),den//d

ZERO=canon([0]);ONE=canon([1]);X=canon([0,1])
def from_f(co):
    co=list(map(F,co));den=lcm(*(c.denominator for c in co))
    return canon([int(c*den) for c in co],den)
def const(c):c=F(c);return canon([c.numerator],c.denominator)
def add(a,b):
    d=lcm(a[1],b[1]);u,v=d//a[1],d//b[1]
    return canon([u*x+v*y for x,y in zip(a[0],b[0])],d)
def neg(a):return tuple(-v for v in a[0]),a[1]
def sub(a,b):return add(a,neg(b))
@lru_cache(maxsize=None)
def mul(a,b):
    c=[0]*35
    for i,x in enumerate(a[0]):
        if x:
            for j,y in enumerate(b[0]):
                if y:c[i+j]+=x*y
    return canon(c,a[1]*b[1])
def div(a,b):
    if not any(b[0][1:]):
        assert b[0][0]
        return canon([v*b[1] for v in a[0]],a[1]*b[0][0])
    inv=from_f(E['kinv']([F(v,b[1]) for v in b[0]]))
    assert mul(inv,b)==ONE
    return mul(a,inv)
@lru_cache(maxsize=None)
def sign(a):
    return E['ksign']([F(v,a[1]) for v in a[0]])
def total(seq):
    out=ZERO
    for v in seq:out=add(out,v)
    return out

@lru_cache(maxsize=None)
def parse_polynomial(text):
    def go(n):
        if isinstance(n,ast.Constant) and type(n.value)==int:return const(n.value)
        if isinstance(n,ast.Name) and n.id=='x':return X
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):return neg(go(n.operand))
        if isinstance(n,ast.BinOp):
            if isinstance(n.op,ast.Pow):
                assert isinstance(n.right,ast.Constant) and 0<=n.right.value<=17
                a=ONE;b=go(n.left)
                for _ in range(n.right.value):a=mul(a,b)
                return a
            f={ast.Add:add,ast.Sub:sub,ast.Mult:mul,ast.Div:div}.get(type(n.op))
            if f:return f(go(n.left),go(n.right))
        raise ValueError(ast.dump(n))
    return go(ast.parse(text.replace('^','**'),mode='eval').body)

# Root isolation is independently justified, not inferred from endpoint signs.
prior=HERE.parent/'master_20260920/audit_repro.py'
P={'__file__':str(prior),'__name__':'library'}
exec(compile(prior.read_text(),str(prior),'exec'),P)
chain=P['sturm'](list(map(F,reversed(PT))))
assert P['variations'](chain,F(3,8))-P['variations'](chain,F(1,2))==1

SQ=[tuple(from_f(v) for v in sq) for sq in E['SQ']]
U=from_f(E['L']);HALF=const(F(1,2))
assert sign(sub(const(F(46756,10000)),U))==1
def vertex(q,k):
    x,y,c,s=SQ[q];e,f=[(1,1),(-1,1),(-1,-1),(1,-1)][k]
    return add(x,mul(HALF,sub(mul(const(e),c),mul(const(f),s)))),add(y,mul(HALF,add(mul(const(e),s),mul(const(f),c))))
def normal(o,m):
    c,s=SQ[o][2:]
    return [(c,s),(neg(s),c),(neg(c),neg(s)),(s,neg(c))][m]
def dot(a,b):return add(mul(a[0],b[0]),mul(a[1],b[1]))
def minus(a,b):return sub(a[0],b[0]),sub(a[1],b[1])
def J(v):return neg(v[1]),v[0]
def pair_atom(o,m,q,k):return sub(dot(normal(o,m),minus(vertex(q,k),SQ[o][:2])),HALF)
def wall_atom(q,side,k):
    x,y=vertex(q,k)
    return {'x>=0':x,'y>=0':y,'x<=L':sub(U,x),'y<=L':sub(U,y)}[side]
def wall_name(q,side,k):return f'wall {side} sq{q} v{k}'
def pair_name(o,m,q,k):return f'pair o{o} m{m} <- sq{q} v{k}'

@lru_cache(maxsize=None)
def gradient(name):
    if name=='<rho: -e_L>':return {51:const(-1)}
    parts=name.split();out={}
    def inc(i,v):out[i]=add(out.get(i,ZERO),v)
    if parts[0]=='wall':
        side=parts[1];q=int(parts[2][2:]);k=int(parts[3][1:])
        assert q!=9 and wall_atom(q,side,k)==ZERO
        axis=0 if side[0]=='x' else 1;s=1 if '>=' in side else -1
        inc(3*q+axis,const(s));inc(3*q+2,mul(const(s),J(minus(vertex(q,k),SQ[q][:2]))[axis]))
        if s<0:inc(51,ONE)
    else:
        o=int(parts[1][1:]);m=int(parts[2][1:]);q=int(parts[4][2:]);k=int(parts[5][1:])
        assert 9 not in (o,q) and pair_atom(o,m,q,k)==ZERO
        n=normal(o,m)
        for ax in (0,1):inc(3*q+ax,n[ax]);inc(3*o+ax,neg(n[ax]))
        inc(3*q+2,dot(n,J(minus(vertex(q,k),SQ[q][:2]))))
        inc(3*o+2,dot(J(n),minus(vertex(q,k),SQ[o][:2])))
    return {i:v for i,v in out.items() if v!=ZERO}

start=time.monotonic();valid={};branch_rows={};invalid_count=0
walls=[]
for q in range(17):
    if q==9:continue
    for side in ('x>=0','y>=0','x<=L','y<=L'):
        for k in range(4):
            v=wall_atom(q,side,k);assert sign(v)>=0
            if v==ZERO:walls.append(wall_name(q,side,k))
for i,j in combinations(set(range(17))-{9},2):
    branches={}
    for o,q in ((i,j),(j,i)):
        for m in range(4):branches[(o,m)]=[pair_atom(o,m,q,k) for k in range(4)]
    best=max(min(map(sign,gs)) for gs in branches.values())
    assert best>=0
    if best>0:continue
    pr=(i,j);valid[pr]=[]
    for om,gs in branches.items():
        if min(map(sign,gs))>=0:
            valid[pr].append(om);o,m=om;q=j if o==i else i
            branch_rows[pr,om]=[pair_name(o,m,q,k) for k,v in enumerate(gs) if v==ZERO]
        else:
            assert any(sign(add(v,const(F(1,20))))<0 for v in gs)
            invalid_count+=1
assert len(valid)==20 and prod(len(v) for v in valid.values())==1024
print('Exact contacts and invalid-branch margin > 1/20 checked.',flush=True)

common=set(walls)
for pr,v in valid.items():
    if len(v)==1:common.update(branch_rows[pr,v[0]])
two=[pr for pr,v in valid.items() if len(v)==2]
corner=[pr for pr,v in valid.items() if len(v)==4]
assert len(two)==8 and corner==[(12,16)]
shared={};expansions=0
def expansion(target,labels):
    assert len(labels)==2
    a,b=map(gradient,labels);v=gradient(target)
    coordinates=sorted(set(a)|set(b)|set(v))
    for p,q in combinations(coordinates,2):
        det=sub(mul(a.get(p,ZERO),b.get(q,ZERO)),mul(a.get(q,ZERO),b.get(p,ZERO)))
        if det!=ZERO:break
    else:raise AssertionError('dependent branch rows')
    x=div(sub(mul(v.get(p,ZERO),b.get(q,ZERO)),mul(v.get(q,ZERO),b.get(p,ZERO))),det)
    y=div(sub(mul(a.get(p,ZERO),v.get(q,ZERO)),mul(a.get(q,ZERO),v.get(p,ZERO))),det)
    if any(add(mul(x,a.get(c,ZERO)),mul(y,b.get(c,ZERO)))!=v.get(c,ZERO) for c in coordinates):return None
    if min(sign(x),sign(y))<0:return None
    assert add(x,y)==ONE
    return x,y
for pr in two:
    shared[pr]=set()
    for name in set(sum((branch_rows[pr,om] for om in valid[pr]),[])):
        if all(expansion(name,branch_rows[pr,om]) is not None for om in valid[pr]):
            shared[pr].add(name);expansions+=len(valid[pr])
    assert len(shared[pr])>=2

path=Path(sys.argv[1]) if len(sys.argv)>1 else SNAP/'packing17_proof_7pc6f5x7/responses/exactlocal2/certificates_exact_K.json'
certs=json.loads(path.read_text())
targets=[('L',None,None)]+[('a',j,s) for j in range(17) if j!=9 for s in (1,-1)]
expected={(om,t) for om in valid[corner[0]] for t in targets}
seen=set();done=0;maxsum=None
for key,rec in certs.items():
    cbtext,ttext=key.split('|');cb=ast.literal_eval(cbtext);tg=ast.literal_eval(ttext)
    assert (cb,tg) in expected and (cb,tg) not in seen;seen.add((cb,tg))
    allowed=common|set(branch_rows[corner[0],cb])|set().union(*shared.values())
    if tg[0]=='a':allowed.add('<rho: -e_L>')
    assert len(rec['support'])==len(rec['multipliers_in_K'])
    assert len(set(rec['support']))==len(rec['support'])
    acc=[ZERO]*52;mu=[]
    for name,pol in zip(rec['support'],rec['multipliers_in_K']):
        assert name in allowed,(key,name)
        lam=parse_polynomial(pol);assert sign(lam)>=0
        if name!='<rho: -e_L>':mu.append(lam)
        for coord,val in gradient(name).items():acc[coord]=add(acc[coord],mul(lam,val))
    rhs=[ZERO]*52;rhs[51 if tg[0]=='L' else 3*tg[1]+2]=ONE if tg[0]=='L' else const(-tg[2])
    assert acc==rhs,key
    if tg[0]=='a':
        m=total(mu);assert sign(sub(const(1024),m))==1
        if maxsum is None or sign(sub(m,maxsum))>0:maxsum=m
    done+=1
    if done%33==0:print(f'{done}/132 base identities and signs passed.',flush=True)
assert seen==expected and done==132

# Rational safety bounds along the entire interpolation segment, not merely
# inside the feasible container. sqrt(2)<10/7 and U<46756/10000 suffice.
eta=F(6,10**6);s2=F(10,7);D=F(7);C=F(8);Lip=F(12);M=F(1024)
assert s2*s2>2
assert s2*F(46756,10000)+F(5,2)*s2*eta<D
assert F(1,2)*(D+F(11,2)*s2)<C
assert D+F(5,2)*s2<Lip
assert M*C*eta<F(1,2)
assert Lip*eta<F(1,40)
result={'status':'PASS','base_identities_checked':done,'exact_shared_expansions':expansions,
        'reduced_branch_assignments_covered':1024,'coverage_method':'132 exact identities plus nonnegative expansions valid for every branch, each expansion preserving coefficient sum',
        'M_strict_upper':1024,'invalid_branches_checked':invalid_count,'invalid_branch_margin_strict_lower':'1/20',
        'repaired_radius_constants':{'D':7,'C':8,'Lip':12,'eta':'6/1000000','MCeta':str(M*C*eta)},
        'root_uniqueness':'independent rational Sturm','elapsed_seconds':round(time.monotonic()-start,3),
        'scope':'Local exclusion at the candidate with all 48 non-square-9 coordinates within eta. Square 9 arbitrary; no global optimality assertion.'}
(HERE/'local_replay_result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
