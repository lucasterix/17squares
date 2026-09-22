"""Independent, standard-library-only rational witness and pinned-gap checks.

The knot checks are complete because each chord is affine between consecutive
vertex coordinates. No sampling or approximate arithmetic decides any assertion.
This checks a relaxation witness, NOT a packing of seventeen squares.
"""
from fractions import Fraction as F
from pathlib import Path
import json

V, s = F(11689, 2500), F(3937, 4000)
d, gamma = V - 4*s, V - 4
c, t = F(4, 5), F(3, 5)
w, half = c+t, F(1, 2)
fat = w - gamma*2*c*t
p = (s+fat/2, 2*s+d-fat/2)
centres = [(z,z) for z in p]

def vertices(centre):
    x,y = centre
    return [(x+a*c-b*t, y+a*t+b*c)
            for a in (-half,half) for b in (-half,half)]

def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]

def separate(P,Q,axes):
    for a in axes:
        u,v = [dot(a,x) for x in P], [dot(a,x) for x in Q]
        if max(u)<=min(v) or max(v)<=min(u):
            return a
    return None

axes = [(F(1),F(0)),(F(0),F(1)),(c,t),(-t,c)]
polygons = [vertices(z) for z in centres]
assert c*c+t*t == 1
assert all(0<=x<=V and 0<=y<=V for P in polygons for x,y in P)
assert separate(*polygons, axes) is not None

def band(k):
    return k*s+d, (k+1)*s

grid_checks=[]
for i,P in enumerate(polygons):
    for k in range(4):
        for l in range(4):
            x0,x1=band(k); y0,y1=band(l)
            box=[(x0,y0),(x0,y1),(x1,y0),(x1,y1)]
            axis=separate(P,box,axes)
            assert axis is not None, (i,k,l)
            grid_checks.append([i,k,l,axis])

def chord(x,z):
    return max(F(0),min(1/c,(w/2-abs(x-z))/(c*t)))

knots=sorted({z+e for z in p
              for e in (-w/2,-(c-t)/2,(c-t)/2,w/2)})
budget=[]
for k in range(4):
    lo,hi=band(k)
    checks=sorted({lo,hi}|{x for x in knots if lo<x<hi})
    maximum=max(sum(chord(x,z) for z in p) for x in checks)
    bound=gamma+int(k==1)
    assert maximum<=bound, (k,maximum,bound)
    budget.append(dict(column=k, maximum=maximum, bound=bound, knots=checks))
# The horizontal profiles are identical, since each centre is diagonal and
# swapping coordinates leaves this square's chord LENGTH profile unchanged.

# The proved pinned-gap condition excludes this witness: find an exact
# interior point of Q1 in B_1 x C_0. Its row is full when lambda=1.
bad_point=(F(168,100), F(98,100))
assert 1+gamma < bad_point[0] < 2
assert d < bad_point[1] < s
offset=(bad_point[0]-p[0],bad_point[1]-p[0])
products=[dot(offset,(c,t)),dot(offset,(-t,c))]
assert all(abs(v)<half for v in products)

# Robustness of the combinatorial argument under transitions: exhaust every
# one-dimensional monotone reassignment on n=2 and n=3 full labelled rows.
# This is only a regression, not the proof of the general theorem.
from itertools import product
row_regressions=0
for n in (2,3,4):
    for after in product(range(n),repeat=n):
        if all(after[i]<=i for i in range(n)) and len(set(after))==n:
            assert after==tuple(range(n))
        row_regressions+=1

result=dict(status="EXACT_PASS", V=V, s=s, d=d, gamma=gamma,
    frame=[c,t], centres=centres, vertices=polygons,
    constant_hole=[1,1], grid_separations=grid_checks,
    chord_budget_both_axes=budget,
    pinned_gap_rejection=dict(point=bad_point, dot_products=products,
                              forbidden_rectangle="B_1 x C_0"),
    full_row_regression_cases=row_regressions)
path=Path(__file__).with_name("witness_certificate.json")
path.write_text(json.dumps(result,indent=2,default=str)+"\n")
print("EXACT_PASS: containment, pair separation, 32 empty grid rectangles,")
print("constant missing cell (1,1), and both continuous M+ budgets.")
print("EXACT_PASS: new pinned-gap theorem REJECTS this relaxation witness.")
print("Centres:",p)
print("Forbidden interior point:",bad_point,"dot products:",products)
print("Certificate:",path)
