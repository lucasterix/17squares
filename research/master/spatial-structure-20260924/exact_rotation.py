"""Exact one-square rotation sets. Standard library; no floating-point decisions.

q=tan(theta/2), 0<=q<=1, with q=0 and q=1 identified. Each separating
axis branch consists of four quadratic inequalities. Contacts are retained.
This computes a fixed-centre, fixed-obstacle problem, not global packing.
"""
from fractions import Fraction as F
from functools import cmp_to_key
from math import gcd, isqrt, lcm


class Root:
    def __init__(self, coeff, branch):
        self.coeff, self.branch = coeff, branch
        c, b, a = coeff
        self.D = b*b-4*a*c
        t = isqrt(self.D)
        assert t*t < self.D
        self.lo, self.hi = F(t), F(t+1)

    def bounds(self):
        _, b, a = self.coeff
        if self.branch > 0:
            return ((-b+self.lo)/(2*a), (-b+self.hi)/(2*a))
        return ((-b-self.hi)/(2*a), (-b-self.lo)/(2*a))

    def refine(self):
        m = (self.lo+self.hi)/2
        if m*m < self.D:
            self.lo = m
        else:
            self.hi = m

    def key(self):
        return self.coeff, self.branch


def cmp(x, y):
    if isinstance(x, F) and isinstance(y, F):
        return (x > y)-(x < y)
    if isinstance(x, Root) and isinstance(y, Root) and x.key() == y.key():
        return 0
    while True:
        xl, xu = (x,x) if isinstance(x,F) else x.bounds()
        yl, yu = (y,y) if isinstance(y,F) else y.bounds()
        if xu < yl: return -1
        if yu < xl: return 1
        if isinstance(x,Root): x.refine()
        if isinstance(y,Root): y.refine()


def primitive(p):
    den = lcm(*(x.denominator for x in p))
    z = [int(x*den) for x in p]
    g = gcd(*z)
    if not g: return (0,0,0)
    z = [x//g for x in z]
    if next(x for x in reversed(z) if x) < 0: z = [-x for x in z]
    return tuple(z)


def roots(p):
    c,b,a = primitive(p)
    if a == 0: return [] if b == 0 else [F(-c,b)]
    d = b*b-4*a*c
    if d < 0: return []
    s = isqrt(d)
    if s*s == d:
        return list(set([F(-b-s,2*a), F(-b+s,2*a)]))
    return [Root((c,b,a),-1),Root((c,b,a),1)]


def sign_at(p, x):
    c,b,a = p
    if isinstance(x,F):
        v=c+b*x+a*x*x
        return (v>0)-(v<0)
    C,B,A = x.coeff
    r0, r1 = c-a*F(C,A), b-a*F(B,A)
    if not r1: return (r0>0)-(r0<0)
    return cmp(x,-r0/r1)*((r1>0)-(r1<0))


def between(x,y):
    assert cmp(x,y)<0
    while True:
        xu = x if isinstance(x,F) else x.bounds()[1]
        yl = y if isinstance(y,F) else y.bounds()[0]
        if xu<yl: return (xu+yl)/2
        if isinstance(x,Root): x.refine()
        if isinstance(y,Root): y.refine()


def describe(x):
    if isinstance(x,F): return {'rational':str(x)}
    lo,hi=x.bounds()
    return {'polynomial_ascending':list(x.coeff),'branch':x.branch,
            'enclosure':[str(lo),str(hi)]}


def dot(x,y): return sum(a*b for a,b in zip(x,y))
def J(x): return (-x[1],x[0])
def vertices(p,u,l=F(1)):
    v=J(u)
    return [tuple(p[k]+l*(sx*u[k]+sy*v[k])/2 for k in (0,1))
            for sx in (-1,1) for sy in (-1,1)]
def trigrow(a,b,d):
    # a*cos(theta)+b*sin(theta)+d >= 0, multiply by 1+q^2.
    return (a+d,2*b,d-a)


def pair_branches(centre, obstacle_centre, frame, moving_side=F(1), obstacle_side=F(1)):
    assert dot(frame,frame)==1
    d=tuple(obstacle_centre[k]-centre[k] for k in (0,1))
    corners=vertices((F(0),F(0)),(F(1),F(0)),moving_side)
    branches=[]
    # Directed axes of the fixed obstacle, directed from moving to fixed.
    for axis in (frame,J(frame)):
        for s in (-1,1):
            n=tuple(s*x for x in axis)
            branches.append([trigrow(-dot(n,v),-dot(n,J(v)),
                                      dot(n,d)-obstacle_side/2) for v in corners])
    # Directed axes of the moving square; every obstacle vertex must lie
    # beyond its side. The fixed square need not be individually contained.
    obstacle_vertices=vertices(d,frame,obstacle_side)
    for n in ((F(1),F(0)),(F(-1),F(0)),(F(0),F(1)),(F(0),F(-1))):
        branches.append([trigrow(dot(n,z),dot(J(n),z),-moving_side/2)
                         for z in obstacle_vertices])
    return branches


def containment_branches(centre,L,moving_side=F(1)):
    margin=min(centre[0],centre[1],L-centre[0],L-centre[1])
    # cos and sin are nonnegative on the selected quarter-turn chart.
    return [[trigrow(-moving_side/2,-moving_side/2,margin)]]


def solve(factors):
    """Intersection of factors, each a union of closed quadratic branches."""
    points=[F(0),F(1)]
    for branches in factors:
        for branch in branches:
            for p in branch:
                points.extend(r for r in roots(p) if cmp(r,F(0))>=0 and cmp(r,F(1))<=0)
    points.sort(key=cmp_to_key(cmp))
    unique=[]
    for p in points:
        if not unique or cmp(p,unique[-1]): unique.append(p)
    points=unique
    def good(t):
        return all(any(all(sign_at(p,t)>=0 for p in branch) for branch in branches)
                   for branches in factors)
    point_ok=[good(p) for p in points]
    samples=[between(x,y) for x,y in zip(points,points[1:])]
    cell_ok=[good(q) for q in samples]
    # Closedness is an independently useful guard against dropping contacts.
    assert all(not ok or point_ok[i] and point_ok[i+1] for i,ok in enumerate(cell_ok))
    assert point_ok[0]==point_ok[-1], 'orientation chart endpoints must agree'
    parts=[]
    i=0
    while i<len(points):
        if not point_ok[i]: i+=1;continue
        j=i
        while j<len(cell_ok) and cell_ok[j]: j+=1
        parts.append((points[i],points[j]))
        i=j+1
    count=len(parts)
    if count>1 and cmp(parts[0][0],F(0))==0 and cmp(parts[-1][1],F(1))==0: count-=1
    witness=next((q for q,ok in zip(samples,cell_ok) if ok),None)
    if witness is None: witness=next((q for q,ok in zip(points,point_ok) if ok),None)
    return {'feasible':bool(parts),'circle_components':count,'event_count':len(points),
            'components_chart':[[describe(a),describe(b)] for a,b in parts],
            'witness':None if witness is None else describe(witness)}


def square_data(obj):
    return ((F(obj['x']),F(obj['y'])),(F(obj['cos']),F(obj['sin'])))
