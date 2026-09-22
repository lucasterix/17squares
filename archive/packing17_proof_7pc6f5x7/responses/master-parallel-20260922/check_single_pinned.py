"""Exact counterexample to a single-square universal probe-hitting lemma.

This square satisfies all enhanced single-square necessary conditions with
constant missing indices (0,0), but misses J x J altogether. It is NOT a
counterexample to exclusion of a pair, nor to the packing problem.
"""
from fractions import Fraction as F
from pathlib import Path
import json

V=F(11689,2500); s=F(3937,4000); d=V-4*s; gamma=V-4
c,t=F(21,29),F(-20,29); p=F(67,50); h=F(1,2)
assert c*c+t*t==1
P=[(p+a*c-b*t,p+a*t+b*c) for a in (-h,h) for b in (-h,h)]
assert all(0<=x<=V and 0<=y<=V for x,y in P)
axes=[(1,0),(0,1),(c,t),(-t,c)]
C=[(k*s+d,(k+1)*s) for k in range(4)]
B=[(k+gamma,F(k+1)) for k in range(4)]

def certificate(box):
    x0,x1,y0,y1=box
    R=[(x,y) for x in (x0,x1) for y in (y0,y1)]
    for nx,ny in axes:
        a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in R]
        if max(a)<=min(b) or max(b)<=min(a):
            return [nx,ny,min(a),max(a),min(b),max(b)]
    raise AssertionError(('nonempty interior intersection',box))

grid=[dict(k=k,l=l,separation=certificate((*C[k],*C[l])))
      for k in range(4) for l in range(4)]
pin_x=[dict(k=k,l=l,separation=certificate((*C[k],*B[l])))
       for k in (1,2,3) for l in range(4)]
pin_y=[dict(k=k,l=l,separation=certificate((*B[k],*C[l])))
       for k in range(4) for l in (1,2,3)]
fat=c+abs(t)-gamma*2*c*abs(t)
assert 0<p-fat/2<s<p+fat/2<s+d
assert 1/c < 1+gamma
# Thus {chord>gamma} meets only C_0 in each direction, and the deficient
# chord bound gamma+1 holds everywhere; all M+ inequalities hold exactly.
result=dict(status='EXACT_PASS',centre=[p,p],frame=[c,t],vertices=P,
    constant_hole=[0,0],fat_interval=[p-fat/2,p+fat/2],
    grid_separations=grid,pinned_column_separations=pin_x,
    pinned_row_separations=pin_y,
    conclusion='No single-square theorem can force a J x J probe under these conditions.')
path=Path(__file__).with_name('single_pinned_certificate.json')
path.write_text(json.dumps(result,indent=2,default=str)+'\n')
print('EXACT_PASS: all 16 grid rectangles empty; all 24 full-line pinned')
print('rectangles empty; M+ in both axes; constant missing indices (0,0).')
print('A fixed or variable probe-hitting assertion for EVERY single square is false.')
