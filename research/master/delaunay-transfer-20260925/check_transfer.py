#!/usr/bin/env python3
"""Exact author controls, not a replacement for the continuum proofs.

No dependencies, input downloads, nonlinear search, or E1 approximation.
Polynomial identities are checked coefficientwise. Geometric examples use
Fraction throughout, including disjointness, empty circumcircles and areas.
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json

COUNT = 0
def require(value, message):
    global COUNT
    COUNT += 1
    if not value:
        raise ArithmeticError(message)

class Poly:
    def __init__(self, d):
        self.d = {k: F(v) for k,v in d.items() if v}
    @staticmethod
    def scalar(x): return x if isinstance(x, Poly) else Poly({(0,0,0): x})
    def __add__(self, other):
        other = self.scalar(other); d = self.d.copy()
        for k,v in other.d.items(): d[k] = d.get(k,0)+v
        return Poly(d)
    __radd__ = __add__
    def __neg__(self): return Poly({k:-v for k,v in self.d.items()})
    def __sub__(self, o): return self + -self.scalar(o)
    def __rsub__(self, o): return self.scalar(o) + -self
    def __mul__(self, other):
        other=self.scalar(other);d={}
        for k,v in self.d.items():
            for l,w in other.d.items():
                m=tuple(x+y for x,y in zip(k,l));d[m]=d.get(m,0)+v*w
        return Poly(d)
    __rmul__=__mul__
    def __pow__(self, n):
        r=self.scalar(1)
        for _ in range(n):r=r*self
        return r

a,b,t=[Poly({tuple(int(i==j) for i in range(3)):1}) for j in range(3)]
c=2+t;s=a+b;h0=4*s-4-(a-b)**2
h=2*(a*b+b*c+c*a)-a*a-b*b-c*c
n=a*(b+c-a)+b*(a+c-b)+2*(a+b-c)
require(not (n-(h0+(s-2)*t)).d,'case 1 N identity')
require(not (h-(h0+2*(s-2)*t-t*t)).d,'case 1 H identity')
require(not (n*n-4*h-(h0*(h0-4)+2*(s-2)*(h0-4)*t+((s-2)**2+4)*t*t)).d,'case 1 SOS identity')
n0=a*(8-a);n2=n0+a*t;hupper=n0+2*a*t
require(not (n2*n2-4*hupper-(n0*(n0-4)+2*a*(n0-4)*t+a*a*t*t)).d,'case 2 identity')

metric_cases=0
for a,b,c in combinations([F(i,8) for i in range(8,65)],3):
    h=2*(a*b+b*c+c*a)-a*a-b*b-c*c
    if c<2 or h<=0:continue
    n=min(a,2)*(b+c-a)+min(b,2)*(a+c-b)+min(c,2)*(a+b-c)
    require(n>0 and n*n>=4*h,'metric clipping finite control')
    metric_cases+=1
require(F(4)**2==4*4,'right isosceles equality')
require(F(3)**2<4*3,'unit equilateral is not covered by the metric lemma')

def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def d2(a,b):return sum((x-y)**2 for x,y in zip(a,b))
def area(poly):
    if not poly:return F(0)
    return abs(sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(poly,poly[1:]+poly[:1])))/2
def cot(p,q,r):
    return sum((x-z)*(y-z) for x,y,z in zip(p,q,r))/abs(cross(r,p,q))
def clip(poly, axis, bound, sign):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dp=sign*(p[axis]-bound);dq=sign*(q[axis]-bound)
        if dp>=0:out.append(p)
        if (dp<0<dq) or (dq<0<dp):
            lam=dp/(dp-dq)
            out.append(tuple(p[i]+lam*(q[i]-p[i]) for i in range(2)))
        elif dp<0 and dq==0:out.append(q)
    return out
def incircle(a,b,c,d):
    # CCW abc: positive means d strictly inside the circumcircle.
    rows=[(p[0]-d[0],p[1]-d[1],d2(p,d)) for p in [a,b,c]]
    x,y,z=rows
    return x[0]*(y[1]*z[2]-y[2]*z[1])-x[1]*(y[0]*z[2]-y[2]*z[0])+x[2]*(y[0]*z[1]-y[1]*z[0])

def example(points, triangles, boundary, L):
    for p in points:
        require(all(F(1,2)<=v<=L-F(1,2) for v in p),'contained axis square')
    for p,q in combinations(points,2):
        require(max(abs(p[0]-q[0]),abs(p[1]-q[1]))>=1,'square interiors disjoint')
    edges={};Esum=F(0); areas=[]
    for tri in triangles:
        p,q,r=[points[i] for i in tri]
        require(cross(p,q,r)>0,'positive triangle orientation')
        ar=area([p,q,r]);areas.append(ar);terms=F(0)
        for i,j,k in [(tri[0],tri[1],tri[2]),(tri[1],tri[2],tri[0]),(tri[2],tri[0],tri[1])]:
            ct=cot(points[i],points[j],points[k]);w=max(F(0),d2(points[i],points[j])-2)/4
            edges.setdefault(tuple(sorted([i,j])),[]).append((ct,w))
            terms+=w*ct
        require(ar-terms>=F(1,2),'local clipped inequality')
        Esum+=ar-terms-F(1,2)
        for i in set(range(len(points)))-set(tri):
            require(incircle(p,q,r,points[i])<=0,'empty circumcircle')
    I=B=F(0)
    boundary_edges={tuple(sorted((i,j))) for i,j in zip(boundary,boundary[1:]+boundary[:1])}
    for e,vals in edges.items():
        require(len(vals)==(1 if e in boundary_edges else 2),'edge incidence')
        score=sum(ct*w for ct,w in vals)
        if len(vals)==2:
            require(sum(ct for ct,w in vals)>=0,'Delaunay cotangent sign');I+=score
        else:B+=score
    A=area([points[i] for i in boundary]); n=len(points); nb=len(boundary)
    require(len(triangles)==2*n-nb-2,'Euler count')
    require(sum(areas)==A,'triangles cover hull area')
    require(A==n-F(nb,2)-1+Esum+I+B,'exact transfer identity')
    fm=[]
    for i in boundary:
        x,y=points[i]
        sq=[(x-F(1,2),y-F(1,2)),(x+F(1,2),y-F(1,2)),(x+F(1,2),y+F(1,2)),(x-F(1,2),y+F(1,2))]
        for ax,bd,sg in [(0,F(1,2),1),(0,L-F(1,2),-1),(1,F(1,2),1),(1,L-F(1,2),-1)]:
            sq=clip(sq,ax,bd,sg)
        fm.append(1-area(sq))
    rhs=(L-1)**2+1+sum(min(F(1,2),f) for f in fm)-I-B
    require(n<=rhs,'wall frame inequality')
    return {'n':n,'b':nb,'hull_area':str(A),'triangle_areas':list(map(str,areas)),'E':str(Esum),'I':str(I),'B':str(B),'wall_bound_rhs':str(rhs),'frame_masses':list(map(str,fm))}

raw=[(F(0),F(0)),(F(1),F(-1,10)),(F(6,5),F(6,5)),(F(-1,10),F(1))]
require(all(cross(raw[i],raw[(i+1)%4],raw[(i+2)%4])>0 for i in range(4)),'strict convex hull control')
require(d2(raw[0],raw[2])==F(72,25) and d2(raw[1],raw[3])==F(121,50),'both diagonals long')
require(cot(raw[1],raw[3],raw[0])==F(-20,99),'obtuse cotangent')
require(cot(raw[1],raw[3],raw[2])==F(52,165),'opposite cotangent')
long_control=example([tuple(v+F(3,5) for v in p) for p in raw],[(0,1,3),(1,2,3)],[0,1,2,3],F(23,10))
pts=[(F(x)+F(1,2),F(y)+F(1,2)) for y in range(3) for x in range(3)]
tris=[]
for y in range(2):
    for x in range(2):
        k=3*y+x;tris.extend([(k,k+1,k+4),(k,k+4,k+3)])
grid=example(pts,tris,[0,1,2,5,8,7,6,3],F(3))
require(grid['wall_bound_rhs']=='9','sharp grid boundary control')
out={'kind':'exact author formula and finite geometric controls; continuum proof is in TeX','checks':COUNT,'metric_cases':metric_cases,'long_interior_deficit_control':long_control,'sharp_grid':grid}
Path(__file__).with_name('TRANSFER_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
