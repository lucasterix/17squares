#!/usr/bin/env python3
"""Exact constants and actual small-packing controls; no search or continuum claim by sampling."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError('Assertions must remain enabled')
s, V, eps = F(3937,4000), F(11689,2500), F(1,64)
d=V-4*s
assert 1-s*(1+eps)==F(19,51200)>0
assert 0<=d<s<1 and d==F(3693,5000)<F(3,4)
assert (d+2)**2<8 and F(11,8)**2<2
d11=F(39,10)-3*s
assert d11==F(3789,4000) and 0<=d11<s<1

def dot(x,y): return sum(a*b for a,b in zip(x,y))
def perp(u): return (-u[1],u[0])
def vertices(p,u):
    return [(p[0]+e*u[0]/2+f*perp(u)[0]/2,p[1]+e*u[1]/2+f*perp(u)[1]/2)
            for e,f in [(1,1),(-1,1),(-1,-1),(1,-1)]]
def verify(L,poses):
    polys=[]
    for p,u in poses:
        assert dot(u,u)==1
        poly=vertices(p,u);assert all(0<=x<=L and 0<=y<=L for x,y in poly);polys.append(poly)
    margins=[]
    for i,j in combinations(range(len(poses)),2):
        vals=[]
        for v in [poses[i][1],perp(poses[i][1]),poses[j][1],perp(poses[j][1])]:
            a=[dot(x,v) for x in polys[i]];b=[dot(x,v) for x in polys[j]]
            vals.append(max(min(a)-max(b),min(b)-max(a)))
        margins.append(max(vals));assert margins[-1]>=0,(i,j,margins[-1])
    return {'square_count':len(poses),'L':str(L),'min_pair_SAT_margin':str(min(margins))}
axis=(F(1),F(0));rot=(F(119,169),F(120,169))
# B=.88<1 allows two other centres. All five obstacles/insertions are ACTUAL
# unit squares, so this also rejects an overstrong universal one-centre rule.
two=[((F(1,2),y),axis) for y in [F(1,2),F(97,50),F(169,50)]]
two += [((F(149,100),y),rot) for y in [F(61,50),F(133,50)]]
c2=verify(F(97,25),two)
assert F(97,25)-3==F(22,25)<1
assert (F(22,25)+2)**2>8
assert sum(1 for (x,y),u in two[3:] if 1<x<F(3,2))==2
# Four owners, one inserted square: sharpness of 'at most one' as a count.
one=[((F(1,2),y),axis) for y in [F(1,2),F(2),F(3),F(4)]]
one += [((F(149,100),F(5,4)),rot)]
c1=verify(V,one)
assert (V-4+2)**2<8
# A sixteen-square grid is a valid nonempty availability control.
grid=[((F(1,2)+i,F(1,2)+j),axis) for i in range(4) for j in range(4)]
cg=verify(V,grid)
phase=F(4,5);assert d<phase<s
full=[]
for k in range(4):
    X=phase+k*s
    owners=[i for i,(p,u) in enumerate(grid) if abs(p[0]-X)<s/2]
    assert len(owners)==4
    for sign in [-1,1]:
        others=[i for i,(p,u) in enumerate(grid) if i not in owners and 0<sign*(p[0]-X)<F(1,2)]
        assert len(others)<=1
    full.append({'line':str(X),'owners':owners})
out={'status':'PASS','constants':{'V':str(V),'s':str(s),'d17':str(d),'d11_at_V_3.9':str(d11),'core_margin':str(1-s*(1+eps))},
     'two_centres_control':c2,'one_centre_control':c1,'sixteen_grid_control':cg,'four_full_columns_control':full,
     'scope':'These finite exact controls do not prove the general theorem; the standalone analytic proof is independently unaudited.'}
Path(__file__).with_name('CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS constants and three actual-packing controls')
