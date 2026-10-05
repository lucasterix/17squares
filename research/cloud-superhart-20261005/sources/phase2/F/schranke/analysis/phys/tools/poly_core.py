"""Rationale Quadratpolynome und analytische Taylor-Obergrenzen.

Polynome sind Dictionaries {((Variablenindex,Potenz),...): Fraction}.
Alle Aussagen beziehen sich auf die explizite rationale Karte, nicht auf einen Zensus.
"""
from fractions import Fraction as F
from math import comb

def add(*ps):
    q={}
    for p in ps:
        for k,v in p.items():q[k]=q.get(k,F(0))+v
    return {k:v for k,v in q.items() if v}

def scale(p,a):return {k:v*a for k,v in p.items() if v*a}
def constant(a):return {():F(a)} if a else {}
def variable(i):return {((i,1),):F(1)}
def mul(p,q):
    out={}
    for a,va in p.items():
        for b,vb in q.items():
            powers=dict(a)
            for i,n in b:powers[i]=powers.get(i,0)+n
            k=tuple(sorted(powers.items()));out[k]=out.get(k,F(0))+va*vb
    return {k:v for k,v in out.items() if v}
def derivative(p,i):
    out={}
    for key,v in p.items():
        powers=dict(key);n=powers.get(i,0)
        if n:
            if n==1:del powers[i]
            else:powers[i]=n-1
            k=tuple(sorted(powers.items()));out[k]=out.get(k,F(0))+n*v
    return out
def shift(p,center):
    out={}
    for key,v in p.items():
        terms={():v}
        for i,n in key:
            terms=mul(terms,{(((i,k),) if k else ()):F(comb(n,k))*center[i]**(n-k) for k in range(n+1)})
        out=add(out,terms)
    return out
def interval(p,radii):
    lo=F(0);hi=F(0)
    for key,v in p.items():
        # Chaque monôme est centré; parité paire donne [0,r^n].
        a=b=F(1)
        for i,n in key:
            rb=radii[i]**n;rl=F(0) if n%2==0 else -rb
            products=[a*rl,a*rb,b*rl,b*rb];a=min(products);b=max(products)
        x=v*a;y=v*b;lo+=min(x,y);hi+=max(x,y)
    return lo,hi

def vectors(i):
    t=variable(3*i+2);tt=mul(t,t);d=add(constant(1),tt)
    u=[add(constant(1),scale(tt,-1)),scale(t,2)]
    v=[scale(t,-2),add(constant(1),scale(tt,-1))]
    return d,u,v

def walls(i,T):
    d,u,v=vectors(i);coords=[variable(3*i),variable(3*i+1)];out=[]
    for sigma in [-1,1]:
        for tau in [-1,1]:
            for axis in [0,1]:
                corner=scale(add(scale(u[axis],sigma),scale(v[axis],tau)),F(1,2))
                positive=add(mul(coords[axis],d),corner)
                negative=add(mul(add(constant(T),scale(coords[axis],-1)),d),scale(corner,-1))
                out.extend([positive,negative])
    return out

def wall_contact_jets(contacts,n,center,radii,T):
    """Explizite Zusatzhypothese: eine bezeichnete Eckwand wird berührt.

    Nur im neuen contact-Zertifikattyp zulässig. Keine Folge eines Kastens.
    Beide Polynomvorzeichen kodieren die Gleichung exakt, da 1+t²>0.
    """
    out=[];seen=set()
    for rec in contacts:
        assert set(rec)=={'square','axis','m','kappa','sigma'}
        i=rec['square'];axis=rec['axis'];kap=rec['kappa'];sig=rec['sigma'];m=F(rec['m'])
        assert type(i) is int and 0<=i<n and i not in seen;seen.add(i)
        assert type(axis) is int and axis in [0,1] and type(kap) is int and type(sig) is int and sig in [-1,1]
        assert (m==0 and kap==1) or (m==T and kap==-1)
        lo=center[3*i+2]-radii[3*i+2];hi=center[3*i+2]+radii[3*i+2]
        assert (sig==1 and lo>=0) or (sig==-1 and hi<=0)
        assert min(lo,hi)>=-F(17,100) and max(lo,hi)<=F(17,100)
        den,u,v=vectors(i)
        numerator=add(u[0],scale(u[1],sig))
        row=add(mul(add(variable(3*i+axis),constant(-m)),den),scale(numerator,-F(kap,2)))
        out.extend([Jet(row,center,radii),Jet(scale(row,-1),center,radii)])
    return out

def pair_rows(i,j,option):
    owner,other=(i,j) if option<4 else (j,i);edge=option%4
    di,ui,vi=vectors(owner);dj,uj,vj=vectors(other)
    normal=ui if edge<2 else vi
    sign=1 if edge%2==0 else -1
    normal=[scale(p,sign) for p in normal]
    delta=[add(variable(3*other+k),scale(variable(3*owner+k),-1)) for k in [0,1]]
    base=add(*(mul(mul(normal[k],delta[k]),dj) for k in [0,1]),scale(mul(di,dj),F(-1,2)))
    out=[]
    for sigma in [-1,1]:
        for tau in [-1,1]:
            offset=add(*(scale(mul(normal[k],add(scale(uj[k],sigma),scale(vj[k],tau))),F(1,2)) for k in [0,1]))
            out.append(add(base,offset))
    return out

class Jet:
    def __init__(self,p,center,radii,hessian=True):
        self.original=p;self.original_indices=sorted({i for key in p for i,n in key});self.p=shift(p,center);self.c=self.p.get((),F(0))
        indices=sorted({i for key in self.p for i,n in key})
        self.a={i:self.p.get(((i,1),),F(0)) for i in indices}
        self.a={i:x for i,x in self.a.items() if x}
        if not hessian:
            self.h=None;return
        self.h=[]
        for a,i in enumerate(indices):
            dp=derivative(self.p,i)
            for j in indices[a:]:
                dd=derivative(dp,j)
                if not dd:continue
                lo,hi=interval(dd,radii)
                bound=max(F(0),hi) if i==j else max(abs(lo),abs(hi))
                if bound:self.h.append((i,j,bound))
        self.error_indices=sorted({i for a,b,h in self.h for i in [a,b]})
        self.error_cache={}
    def error(self,radii):
        assert self.h is not None,'Dieser reine Polynom-Jet besitzt keine Taylorhülle'
        key=tuple(radii[i] for i in self.error_indices)
        if key in self.error_cache:return self.error_cache[key]
        value=sum((h*radii[i]*radii[j]*(F(1,2) if i==j else 1) for i,j,h in self.h),F(0))
        if len(self.error_cache)>=128:self.error_cache.clear()
        self.error_cache[key]=value
        return value
    def upper(self,radii):
        return self.c+sum((abs(v)*radii[i] for i,v in self.a.items()),F(0))+self.error(radii)

_LOCAL_JETS={}
def local_jets(rows,center,radii):
    """Exakt identische Teilpolynome nur bei identischen relevanten Boxdaten wiederverwenden."""
    result=[]
    for row in rows:
        ids=row.original_indices;key=(id(row.original),tuple(center[i] for i in ids),tuple(radii[i] for i in ids))
        if key not in _LOCAL_JETS:
            if len(_LOCAL_JETS)>=10000:_LOCAL_JETS.clear()
            _LOCAL_JETS[key]=Jet(row.original,center,radii)
        result.append(_LOCAL_JETS[key])
    return result

def combination(jets,weights,radii,target=None):
    c=F(0);a={}
    for row,w in zip(jets,weights):
        assert w>=0
        if not w:continue
        c+=w*(row.c+row.error(radii))
        for i,x in row.a.items():a[i]=a.get(i,F(0))+w*x
    if target is not None:
        extra=target if isinstance(target,dict) else {target[0]:target[1]}
        for index,value in extra.items():a[index]=a.get(index,F(0))+value
    return c+sum((abs(x)*radii[i] for i,x in a.items()),F(0))

def aggregate_combination(jets,weights,radii,target=None):
    """Erst notwendige Polynome addieren, dann zentrierte Monome einschließen."""
    assert len(jets)==len(weights)
    p={}
    for row,w in zip(jets,weights):
        assert w>=0
        if w:p=add(p,scale(row.p,w))
    if target is not None:
        extra=target if isinstance(target,dict) else {target[0]:target[1]}
        for index,value in extra.items():p=add(p,{((index,1),):F(value)})
    return interval(p,radii)[1]

def affine_jet(upper,target,center,radii):
    p=constant(upper+sum((v*center[i] for i,v in target.items()),F(0)))
    for i,v in target.items():p=add(p,scale(variable(i),-v))
    return Jet(p,center,radii)

def box_product_jet(recipe,jets,center,radii):
    if type(recipe) is dict:
        assert set(recipe)=={'row','factors','normalized'} and type(recipe['normalized']) is bool
        row=recipe['row'];factors=recipe['factors'];normalized=recipe['normalized'];assert 1<=len(factors)<=2
    else:
        assert len(recipe)==3
        row,axis,sign=recipe;factors=[[axis,sign]];normalized=False
    assert type(row) is int and 0<=row<len(jets)
    p=jets[row].original
    for entry in factors:
        assert len(entry)==2
        axis,sign=entry;assert type(axis) is int and 0<=axis<len(center) and type(sign) is int and sign in [-1,1]
        factor=add(constant(radii[axis]-sign*center[axis]),scale(variable(axis),sign))
        if normalized:
            assert radii[axis]>0;factor=scale(factor,1/radii[axis])
        p=mul(p,factor)
    return Jet(p,center,radii,hessian=False)

def order_jets(orders,n,center,radii):
    used=set();rows=[]
    for group in orders:
        ids=group['indices'];axis=group['axis']
        assert len(ids)>=2 and axis in [0,1] and len(ids)==len(set(ids))
        assert all(0<=i<n and i not in used for i in ids)
        assert all(center[3*i:3*i+3]==center[3*ids[0]:3*ids[0]+3] and radii[3*i:3*i+3]==radii[3*ids[0]:3*ids[0]+3] for i in ids)
        used.update(ids)
        rows += [Jet(add(variable(3*j+axis),scale(variable(3*i+axis),-1)),center,radii) for i,j in zip(ids,ids[1:])]
    return rows
