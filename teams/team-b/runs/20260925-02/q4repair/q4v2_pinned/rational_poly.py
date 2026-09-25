"""Small exact polynomial/Sturm kernel. Fractions only; degree <=4 consumers.
Author prototype: independent software audit pending.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import gcd,lcm

def P(p):
 p=list(map(F,p))
 while len(p)>1 and not p[-1]:p.pop()
 return tuple(p)
def add(p,q):return P([(p[i] if i<len(p) else 0)+(q[i] if i<len(q) else 0) for i in range(max(len(p),len(q)))])
def neg(p):return tuple(-x for x in p)
def sub(p,q):return add(p,neg(q))
def mul(p,q):
 r=[F(0)]*(len(p)+len(q)-1)
 for i,x in enumerate(p):
  for j,y in enumerate(q):r[i+j]+=x*y
 return P(r)
def scale(p,a):return P([a*x for x in p])
def divrem(p,q):
 p=P(p);q=P(q);assert q!=(0,);r=[F(0)]*max(1,len(p)-len(q)+1)
 while p!=(0,) and len(p)>=len(q):
  i=len(p)-len(q);a=p[-1]/q[-1];r[i]+=a;p=sub(p,(F(0),)*i+scale(q,a))
 return P(r),p
@lru_cache(maxsize=10000)
def gcdp(p,q):
 while q!=(0,):p,q=q,divrem(p,q)[1]
 return scale(p,1/p[-1]) if p!=(0,) else (F(1),)
def derivative(p):return P([i*p[i] for i in range(1,len(p))] or [0])
def ev(p,t):
 v=F(0)
 for a in reversed(p):v=v*t+a
 return v

def primitive(p):
 d=lcm(*(a.denominator for a in p));z=[int(a*d) for a in p];g=gcd(*z)
 if not g:return [0]
 if z[-1]<0:g=-g
 return [a//g for a in z]

@lru_cache(maxsize=10000)
def sturm(p):
 out=[p,derivative(p)]
 if out[-1]==(0,):return (p,)
 while True:
  r=neg(divrem(out[-2],out[-1])[1])
  if r==(0,):break
  # Only positive rescaling preserves a Sturm chain.
  r=scale(r,1/abs(r[-1]));out.append(r)
 return tuple(out)
def variation(p,x):
 signs=[(v>0)-(v<0) for f in sturm(p) if (v:=ev(f,x))!=0]
 return sum(a!=b for a,b in zip(signs,signs[1:]))
def count(p,lo,hi):
 assert lo<hi and ev(p,lo)!=0 and ev(p,hi)!=0
 return variation(p,lo)-variation(p,hi)
def interval_ev(p,lo,hi):
 a=b=F(0)
 for c in reversed(p):
  values=(a*lo,a*hi,b*lo,b*hi);a=min(values)+c;b=max(values)+c
 return a,b

class Root:
 def __init__(self,p,lo,hi):
  self.p=p;self.lo=lo;self.hi=hi;self.exact=None
  assert count(p,lo,hi)==1
 def refine(self):
  if self.exact is not None:return
  m=(self.lo+self.hi)/2
  if ev(self.p,m)==0:self.exact=m;return
  if count(self.p,self.lo,m):self.hi=m
  else:self.lo=m
 def bounds(self):return (self.exact,self.exact) if self.exact is not None else (self.lo,self.hi)
 def description(self):
  if self.exact is not None:return {'rational':str(self.exact)}
  return {'polynomial_ascending':primitive(self.p),'isolating_interval':[str(self.lo),str(self.hi)]}

def value(x):return x.exact if isinstance(x,Root) and x.exact is not None else x

def cmp(x,y):
 while True:
  x,y=value(x),value(y)
  if isinstance(x,F) and isinstance(y,F):return (x>y)-(x<y)
  xl,xu=(x,x) if isinstance(x,F) else x.bounds();yl,yu=(y,y) if isinstance(y,F) else y.bounds()
  if xu<yl:return -1
  if yu<xl:return 1
  if isinstance(x,F):
   if ev(y.p,x)==0:return 0
  elif isinstance(y,F):
   if ev(x.p,y)==0:return 0
  else:
   g=gcdp(x.p,y.p);lo=max(xl,yl);hi=min(xu,yu)
   if len(g)>1 and lo<hi and count(g,lo,hi)==1:return 0
  if isinstance(x,Root):x.refine()
  if isinstance(y,Root):y.refine()

def sign_at(p,x):
 x=value(x)
 if isinstance(x,F):v=ev(p,x);return (v>0)-(v<0)
 g=gcdp(p,x.p)
 if len(g)>1 and count(g,x.lo,x.hi)==1:return 0
 while True:
  x=value(x)
  if isinstance(x,F):return sign_at(p,x)
  lo,hi=interval_ev(p,x.lo,x.hi)
  if lo>0:return 1
  if hi<0:return -1
  x.refine()

def between(x,y):
 assert cmp(x,y)<0
 while True:
  x,y=value(x),value(y)
  xu=x if isinstance(x,F) else x.bounds()[1];yl=y if isinstance(y,F) else y.bounds()[0]
  if xu<yl:return (xu+yl)/2
  if isinstance(x,Root):x.refine()
  if isinstance(y,Root):y.refine()

def roots(p,lo,hi):
 p=P(p)
 if len(p)==1:return []
 p=divrem(p,gcdp(p,derivative(p)))[0]
 for x in (lo,hi):
  if ev(p,x)==0:p=divrem(p,(-x,F(1)))[0]
 if len(p)==1:return []
 n=count(p,lo,hi)
 if not n:return []
 if n==1:return [Root(p,lo,hi)]
 m=(lo+hi)/2
 if ev(p,m)==0:
  q=divrem(p,(-m,F(1)))[0];return roots(q,lo,m)+[m]+roots(q,m,hi)
 return roots(p,lo,m)+roots(p,m,hi)

def describe(x):return {'rational':str(x)} if isinstance(x,F) else x.description()
