"""Exact symbolic checks of the three line-pair cases in Theorem 8.
This checks numerator construction and its degree; it is not a general placement solver.
"""
from fractions import Fraction as F
from pathlib import Path
import json,random

def trim(p):
 p=list(map(F,p))
 while len(p)>1 and not p[-1]:p.pop()
 return p

def add(p,q):return trim([(p[i] if i<len(p) else 0)+(q[i] if i<len(q) else 0) for i in range(max(len(p),len(q)))])
def neg(p):return [-x for x in p]
def sub(p,q):return add(p,neg(q))
def mul(p,q):
 r=[F(0)]*(len(p)+len(q)-1)
 for i,x in enumerate(p):
  for j,y in enumerate(q):r[i+j]+=x*y
 return trim(r)
def scale(p,a):return trim([a*x for x in p])
def divrem(p,q):
 p=trim(p);q=trim(q);assert q!=[0];r=[F(0)]*max(1,len(p)-len(q)+1)
 while p!=[0] and len(p)>=len(q):
  i=len(p)-len(q);a=p[-1]/q[-1];r[i]+=a;p=sub(p,[F(0)]*i+scale(q,a))
 return trim(r),p

def gcdp(p,q):
 while q!=[0]:p,q=q,divrem(p,q)[1]
 return scale(p,1/p[-1]) if p!=[0] else [F(1)]
def ev(p,t):return sum(a*t**i for i,a in enumerate(p))
D=list(map(F,[1,0,1]));C=list(map(F,[1,0,-1]));S=list(map(F,[0,2]));rng=random.Random(419)
def row(kind):
 if kind=='F':
  x=F(rng.randrange(-5,6));y=F(rng.randrange(-5,6))
  if x==y==0:x=F(1)
  n=(scale(D,x),scale(D,y))
 else:n=[(C,S),(neg(S),C),(neg(C),neg(S)),(S,neg(C))][rng.randrange(4)]
 a,b,c=[F(rng.randrange(-7,8)) for _ in range(3)];rhs=add(add(scale(D,a),scale(C,b)),scale(S,c))
 return (*n,rhs)
counts={};largest={};total=0
for types in ['FF','RR','FR']:
 count=0;largest_degree=-1;example=None
 for j in range(120):
  a,b=row(types[0]),row(types[1]);det=sub(mul(a[0],b[1]),mul(a[1],b[0]))
  if det==[0]:continue
  nx=sub(mul(a[2],b[1]),mul(a[1],b[2]));ny=sub(mul(a[0],b[2]),mul(a[2],b[0]))
  for typ in ['F','R']:
   k=row(typ);num=sub(add(mul(k[0],nx),mul(k[1],ny)),mul(k[2],det));g=gcdp(num,det);rn,rem=divrem(num,g);rd,remd=divrem(det,g);assert rem==remd==[0]
   degree=-1 if rn==[0] else len(rn)-1;assert degree<=4
   for t in [F(1,5),F(2,5),F(3,5),F(4,5)]:
    if ev(det,t)==0:continue
    x,y=ev(nx,t)/ev(det,t),ev(ny,t)/ev(det,t)
    direct=(ev(k[0],t)*x+ev(k[1],t)*y-ev(k[2],t))/ev(D,t)
    reduced=ev(rn,t)/(ev(rd,t)*ev(D,t));assert direct==reduced
   count+=1
   if degree>largest_degree:largest_degree=degree;example=[str(x) for x in rn]
 counts[types]=count;largest[types]={'maximum_degree_seen':largest_degree,'numerator_example':example};total+=count
out={'kind':'exact_symbolic_degree_controls_not_a_general_solver','cases':counts,'total':total,'largest':largest,'quartic_solver_implemented':False}
Path(__file__).with_name('QUARTIC_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('QUARTIC STRUCTURE PASS',total,counts)
