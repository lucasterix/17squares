"""Exact necessary common-sine test; no optimizer or trigonometric library.

Every square is (centre, cosine, sine, side), with rational unit frames.
The moving square has unit side and |angle| <= 1/64. Obstacles are fixed.
Returned closed sine intervals are a relaxation, not sufficient for packing.
No independently chosen separation branch is silently made mandatory.
"""
from fractions import Fraction as F
from itertools import product

EPS = F(1, 64)
CLOW = 1 - EPS * EPS / 2


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]


def perp(a):
    return -a[1], a[0]


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def axes(q):
    c, s = q[1:3]
    if c*c+s*s != 1 or q[3] <= 0:
        raise ValueError('square must have a unit frame and positive side')
    return [(c, s), (-s, c)]


def vertices(q):
    u, v = axes(q)
    return [tuple(q[0][j] + q[3]*(a*u[j]+b*v[j])/2 for j in (0, 1))
            for a, b in product((-1, 1), repeat=2)]


def disjoint(a, b):
    va, vb = vertices(a), vertices(b)
    return any(max(dot(n,x) for x in va) <= min(dot(n,x) for x in vb)
               or max(dot(n,x) for x in vb) <= min(dot(n,x) for x in va)
               for n in axes(a)+axes(b))


def merge(intervals):
    out=[]
    for lo, hi in sorted(intervals):
        if lo > hi:
            continue
        if out and lo <= out[-1][1]:
            out[-1]=(out[-1][0],max(hi,out[-1][1]))
        else:
            out.append((lo,hi))
    return out


def intersection(a, b):
    return merge([(max(x,u),min(y,v)) for x,y in a for u,v in b])


def row_interval(rows):
    """Intersect p+b*t >= 0 with -EPS <= t <= EPS, exactly."""
    lo,hi=-EPS,EPS
    for p,b in rows:
        if b>0:
            lo=max(lo,-p/b)
        elif b<0:
            hi=min(hi,-p/b)
        elif p<0:
            return []
    return [(lo,hi)] if lo<=hi else []


def pair_intervals(centre, obstacle, cosine_lower=CLOW):
    """SAT disjunction relaxed only by CLOW <= cos(angle) <= 1.

    Each of eight directed owner-normal branches contributes four vertex
    inequalities. For a row a*cos+b*sin+d >= 0, replace a*cos by its maximum
    on [CLOW,1]. This is necessary even when different rows choose different
    cosines. A single sine is retained across ALL branches and neighbors.
    """
    if not CLOW <= cosine_lower <= 1:
        raise ValueError('invalid cosine bound')
    p,c,s,side=obstacle
    axes(obstacle)
    branches=[]
    unit_corners=list(product((F(-1,2),F(1,2)),repeat=2))
    # Fixed obstacle owns the separating axis directed from moving to fixed.
    for n in axes(obstacle):
        for sign in (-1,1):
            nn=tuple(sign*x for x in n)
            d=dot(nn,sub(p,centre))-side/2
            rows=[]
            for v in unit_corners:
                a=-dot(nn,v)
                b=-dot(nn,perp(v))
                rows.append((d+a*(1 if a>=0 else cosine_lower),b))
            branches+=row_interval(rows)
    # Moving square owns the axis. Every fixed vertex must be beyond its edge.
    for n0 in ((F(1),F(0)),(F(0),F(1))):
        for sign in (-1,1):
            n=tuple(sign*x for x in n0)
            rows=[]
            for v in vertices(obstacle):
                dv=sub(v,centre)
                a,b=dot(n,dv),dot(perp(n),dv)
                rows.append((a*(1 if a>=0 else cosine_lower)-F(1,2),b))
            branches+=row_interval(rows)
    return merge(branches)


def common_intervals(centre, obstacles, cosine_lower=CLOW):
    out=[(-EPS,EPS)]
    for q in obstacles:
        out=intersection(out,pair_intervals(centre,q,cosine_lower))
    return out


def contract_common(centre, obstacles, rounds=3):
    """Sound finite contraction using cos^2+sin^2=1; no convergence claim.

    Return exact rows so every successful empty-domain certificate can be
    replayed. A nonempty result is inconclusive. Optional rounds is a work
    limit, never a proof of feasibility or completeness.
    """
    floor=CLOW
    history=[]
    for _ in range(rounds):
        iv=common_intervals(centre,obstacles,floor)
        history.append({'cosine_lower':floor,'sine_intervals':iv})
        if not iv:
            break
        radius=max(abs(x) for z in iv for x in z)
        updated=max(floor,1-radius*radius/(1+floor))
        if updated==floor:
            break
        floor=updated
    return history


def s2_passes(centre, obstacle):
    p,c,s,side=obstacle
    if side != 1:
        raise ValueError('S2 comparison here is for unit obstacles only')
    dx,dy=sub(p,centre)
    w=abs(c)+abs(s)
    k=(1+w*CLOW-abs(abs(c)-abs(s))*EPS)/2
    return max(abs(c*dx+s*dy),abs(-s*dx+c*dy),
               abs(dx)+EPS*abs(dy),abs(dy)+EPS*abs(dx)) >= k


def rational_frame(m):
    return (1-m*m)/(1+m*m),2*m/(1+m*m)
