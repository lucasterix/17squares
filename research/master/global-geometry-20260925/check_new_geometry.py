"""Independent exact elementary checks; never executes a packing search.

Uses a fixed axis-parallel parent and direct site membership, not either sweep.
It certifies a limitation of one frozen charging function, not a better packing.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import itertools
import json

BASE=Path(__file__).resolve().parent
parent_file=BASE/'candidate_462_base.json'
assert hashlib.sha256(parent_file.read_bytes()).hexdigest()=='056a8ba8b694484cee098f5b194aaa6bbb8099a4d30668d7da1c0bdb3a2abed8'
data=json.loads(parent_file.read_text())
D=data['coordinate_denominator'];L=F(data['L']);A=F(data['A']);N=L*D
assert N.denominator==1
N=int(N);sites=[];weights=[]
for x,y,w in data['point_orbits']:
    assert type(w) is int and w>=0
    orbit=sorted({(a,b) for u,v in [(x,y),(y,x)]
                  for a in (u,N-u) for b in (v,N-v)})
    sites.extend(orbit);weights.extend([w]*len(orbit))
assert len(sites)==len(set(sites))==8988
x=F(4113894,10**6);y=F(499266,10**6)
assert A/2<x<L-A/2 and A/2<y<L-A/2
captured=[abs(F(px,D)-x)<=A/2 and abs(F(py,D)-y)<=A/2
          for px,py in sites]
point_charge=sum(w for hit,w in zip(captured,weights) if hit)
triple_charge=0;total=sum(weights);triple_count=0
for orbit in data['threshold_orbits']:
    w=orbit['weight'];assert type(w) is int and w>=0
    for triple in orbit['triples']:
        assert len(triple)==len(set(triple))==3
        assert all(type(i) is int and 0<=i<len(sites) for i in triple)
        triple_count+=1;total+=w
        if sum(captured[i] for i in triple)>=2:triple_charge+=w
charge=point_charge+triple_charge
assert total==data['budget_units']==16998427356
assert charge==589901223 and 17*charge<total

centres=[(F(19,20),F(1,2)),(F(41,20),F(1,2)),(F(5,2),F(3,2)),
         (F(3,2),F(3,2)),(F(1,2),F(3,2))]
expected={(0,1),(1,2),(2,3),(3,4),(0,4)};actual=set();pairs=[]
for i,j in itertools.combinations(range(5),2):
    dx=abs(centres[i][0]-centres[j][0]);dy=abs(centres[i][1]-centres[j][1])
    assert max(dx,dy)>=1
    r2=dx*dx+dy*dy
    if r2<F(5,4):actual.add((i,j))
    pairs.append(dict(pair=[i,j],distance_squared=str(r2)))
assert actual==expected
assert all(F(1,2)<=px<=F(5,2) and F(1,2)<=py<=F(3,2) for px,py in centres)

out=dict(status='EXACT_C5_AND_FROZEN_FUNCTIONAL_OBSTRUCTION',
         not_a_global_packing_bound=True,
         parent=dict(L=str(L),A=str(A),centre=[str(x),str(y)],
                     point_charge=point_charge,triple_charge=triple_charge,
                     charge=charge,budget=total,deficit=total-17*charge,
                     captured_sites=sum(captured),triple_count=triple_count),
         five_cycle=dict(centres=[[str(v) for v in p] for p in centres],pairs=pairs))
(BASE/'NEW_GEOMETRY_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['status'],charge,total-17*charge)
