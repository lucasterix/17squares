"""Direct vertex/projection verification, without importing solver rows.
Uses the author's polynomial sign kernel; this is not a non-author audit.
"""
from rational_poly import *
from pathlib import Path
from itertools import product,combinations
import json
HERE=Path(__file__).resolve().parent
class RF:
 def __init__(self,n,d=(1,)):
  self.n=P(n) if isinstance(n,(list,tuple)) else P([n]);self.d=P(d)
  g=gcdp(self.n,self.d);self.n=divrem(self.n,g)[0];self.d=divrem(self.d,g)[0]
 def __add__(a,b):
  b=b if isinstance(b,RF) else RF(b);return RF(add(mul(a.n,b.d),mul(b.n,a.d)),mul(a.d,b.d))
 __radd__=__add__
 def __neg__(a):return RF(neg(a.n),a.d)
 def __sub__(a,b):return a+-b if isinstance(b,RF) else a+RF(-b)
 def __mul__(a,b):
  b=b if isinstance(b,RF) else RF(b);return RF(mul(a.n,b.n),mul(a.d,b.d))
 __rmul__=__mul__
 def sgn(a,q):
  ds=sign_at(a.d,q);assert ds;return sign_at(a.n,q)*ds
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def J(a):return -a[1],a[0]
def verts(p,u,side):return [tuple(p[k]+side/2*(s*u[k]+t*J(u)[k]) for k in (0,1)) for s,t in product((-1,1),repeat=2)]
def separate(va,vb,axes,q):
 for n in axes:
  for s in (-1,1):
   if all(((dot(n,b)-dot(n,a))*s).sgn(q)>=0 for a in va for b in vb):return True
 return False
def parse(o):return (RF(F(o['x'])),RF(F(o['y']))),(RF(F(o['cos'])),RF(F(o['sin']))),F(o.get('side','1'))
results={}
for name in ('empty_container','rotated_only','isolated_quadratic','E1V_missing15'):
 d=json.loads((HERE/'controls'/f'{name}.json').read_text());w=json.loads((HERE/'controls'/f'{name}_result.json').read_text())['witness']
 if 'q' in w:
  q=F(w['q']);p=(RF(F(w['x'])),RF(F(w['y'])))
 else:
  qd=w['q_algebraic'];q=Root(P(qd['polynomial_ascending']),*map(F,qd['isolating_interval']))
  p=(RF(w['x_numerator'],w['coordinate_denominator']),RF(w['y_numerator'],w['coordinate_denominator']))
 u=(RF([1,0,-1],[1,0,1]),RF([0,2],[1,0,1]));a=F(d.get('moving_side','1'));L=F(d['L']);va=verts(p,u,a)
 assert all(x.sgn(q)>=0 and (RF(L)-x).sgn(q)>=0 for v in va for x in v)
 if 'centre_box' in d:
  x0,x1,y0,y1=map(F,d['centre_box']);assert all(z.sgn(q)>=0 for z in [p[0]-x0,RF(x1)-p[0],p[1]-y0,RF(y1)-p[1]])
 for o in d['obstacles']:
  b,v,k=parse(o);assert separate(va,verts(b,v,k),[u,J(u),v,J(v)],q)
 results[name]={'status':'PASS','obstacles':len(d['obstacles']),'witness_type':'rational' if isinstance(q,F) else 'algebraic'}
(HERE/'POSITIVE_CHECKS.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
