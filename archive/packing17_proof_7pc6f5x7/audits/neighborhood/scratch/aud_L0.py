"""AUDIT of L0 (separating-axis normal form) in EXACT rational arithmetic.

Independent implementation. Compares
  (A) the report's predicate: exists branch (o,m,q) with min_k <n_{o,m}, P_{q,k}-a_o> - 1/2 >= 0
  (B) ground truth: area of the exact convex-polygon intersection == 0
on adversarial exact-rational configurations (Pythagorean-triple rotations),
including edge-to-edge, corner-to-corner, corner-to-edge contacts, identical
angles, angle differences of exactly pi/2, and overlaps of size 1e-18.
"""
from fractions import Fraction as F
import itertools, random

# a "square" is (cx,cy,c,s) with c^2+s^2=1 exactly (rational rotation)
ROTS = [(F(1),F(0)), (F(3,5),F(4,5)), (F(4,5),F(3,5)), (F(5,13),F(12,13)),
        (F(12,13),F(5,13)), (F(-3,5),F(4,5)), (F(0),F(1)), (F(-4,5),F(-3,5)),
        (F(8,17),F(15,17)), (F(20,29),F(21,29)), (F(-1),F(0)), (F(7,25),F(24,25))]

def verts(S):
    cx,cy,c,s = S
    out=[]
    for e1,e2 in ((1,1),(-1,1),(-1,-1),(1,-1)):
        rx = F(e1*c - e2*s, 1) if False else (e1*c - e2*s)/2
        ry = (e1*s + e2*c)/2
        out.append((cx+rx, cy+ry))
    return out   # in convex (CCW) order for e-order (1,1),(-1,1),(-1,-1),(1,-1)

def normals(S):
    cx,cy,c,s = S
    return [(c,s),(-s,c),(-c,-s),(s,-c)]

def predicate_report(A,B):
    """(A) the report's L0 predicate: interiors disjoint?"""
    for (o,q) in ((A,B),(B,A)):
        ax,ay = o[0],o[1]
        for n in normals(o):
            m = min(n[0]*(P[0]-ax)+n[1]*(P[1]-ay) - F(1,2) for P in verts(q))
            if m >= 0:
                return True
    return False

def clip(poly, a, b):
    """Sutherland-Hodgman: keep the part of poly on the left of directed edge a->b."""
    def side(p):  # >0 strictly left
        return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
    out=[]
    n=len(poly)
    for i in range(n):
        cur=poly[i]; nxt=poly[(i+1)%n]
        sc=side(cur); sn=side(nxt)
        if sc >= 0: out.append(cur)
        if (sc > 0 and sn < 0) or (sc < 0 and sn > 0):
            t = sc/(sc-sn)
            out.append((cur[0]+t*(nxt[0]-cur[0]), cur[1]+t*(nxt[1]-cur[1])))
    return out

def area2(poly):
    s=F(0)
    n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        s += x1*y2-x2*y1
    return s

def ccw(poly):
    return poly if area2(poly) >= 0 else poly[::-1]

def truth_disjoint_interiors(A,B):
    """(B) ground truth via exact polygon clipping: interiors disjoint iff area==0."""
    P = ccw(verts(A)); Q = ccw(verts(B))
    R = P
    for i in range(len(Q)):
        if not R: break
        R = clip(R, Q[i], Q[(i+1)%len(Q)])
    if len(R) < 3: return True
    return area2(R) == 0

def run(cases, label):
    bad=[]
    for A,B in cases:
        p = predicate_report(A,B); t = truth_disjoint_interiors(A,B)
        if p != t: bad.append((A,B,p,t))
    print('%-34s n=%5d  disagreements=%d' % (label, len(cases), len(bad)))
    for b in bad[:6]: print('   MISMATCH', b)
    return len(bad)

random.seed(7)
tot=0

# ---- 1. random exact-rational pairs, dense (many overlaps + many contacts)
cases=[]
for _ in range(4000):
    A=(F(random.randint(-30,30),10), F(random.randint(-30,30),10))+random.choice(ROTS)
    B=(F(random.randint(-30,30),10), F(random.randint(-30,30),10))+random.choice(ROTS)
    cases.append((A,B))
tot+=run(cases,'random rational, grid 1/10')

# ---- 2. EXACT edge-to-edge contact (translate B by exactly one unit normal of A)
cases=[]
for rot in ROTS:
    A=(F(0),F(0))+rot
    for n in normals(A):
        for extra in (F(0), F(1,7), F(-2,7)):   # slide along the shared edge
            t=(-n[1],n[0])
            B=(n[0]+extra*t[0], n[1]+extra*t[1])+rot
            cases.append((A,B))
            # same but nudged 1e-18 INTO A  -> interiors must meet
            Bin=(n[0]*(1-F(1,10**18))+extra*t[0], n[1]*(1-F(1,10**18))+extra*t[1])+rot
            cases.append((A,Bin))
            Bout=(n[0]*(1+F(1,10**18))+extra*t[0], n[1]*(1+F(1,10**18))+extra*t[1])+rot
            cases.append((A,Bout))
tot+=run(cases,'edge-to-edge +/- 1e-18')

# ---- 3. corner-to-corner: place B so one of its vertices equals a vertex of A
cases=[]
for rotA in ROTS[:6]:
    A=(F(0),F(0))+rotA
    for rotB in ROTS:
        for vA in verts(A):
            for k in range(4):
                B0=(F(0),F(0))+rotB
                vB=verts(B0)[k]
                B=(vA[0]-vB[0], vA[1]-vB[1])+rotB
                cases.append((A,B))
tot+=run(cases,'corner-to-corner exact')

# ---- 4. corner of B exactly on an edge of A (vertex-edge contact)
cases=[]
for rotA in ROTS[:5]:
    A=(F(0),F(0))+rotA
    VA=verts(A)
    for ei in range(4):
        p,q = VA[ei], VA[(ei+1)%4]
        for lam in (F(1,3),F(1,2),F(3,4)):
            X=(p[0]+lam*(q[0]-p[0]), p[1]+lam*(q[1]-p[1]))
            for rotB in ROTS:
                for k in range(4):
                    B0=(F(0),F(0))+rotB
                    vB=verts(B0)[k]
                    B=(X[0]-vB[0], X[1]-vB[1])+rotB
                    cases.append((A,B))
tot+=run(cases,'vertex-on-edge exact')

# ---- 5. identical / coincident squares and 90-degree relatives
cases=[]
for rot in ROTS:
    A=(F(0),F(0))+rot
    cases.append((A,A))
    c,s=rot
    cases.append((A,(F(0),F(0),-s,c)))       # +90 deg: same square
    cases.append((A,(F(0),F(0),-c,-s)))      # +180
    for d in (F(1,10**15), F(1,10**6), F(999999,10**6)):
        cases.append((A,(d,F(0))+rot))
        cases.append((A,(d,F(0),-s,c)))
tot+=run(cases,'identical / 90deg / near-coincident')

# ---- 6. "cross" configurations where only the OTHER square's normals separate
cases=[]
for rotA in ROTS:
    for rotB in ROTS:
        A=(F(0),F(0))+rotA
        for d in (F(101,100), F(141,100), F(1), F(99,100), F(7,5)):
            for th in range(8):
                nn = normals((F(0),F(0))+ROTS[th%len(ROTS)])[0]
                B=(d*nn[0], d*nn[1])+rotB
                cases.append((A,B))
tot+=run(cases,'cross/oblique offsets')

print('TOTAL disagreements over all adversarial families:', tot)
