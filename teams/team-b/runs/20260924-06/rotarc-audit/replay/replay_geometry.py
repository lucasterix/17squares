"""Independent direct support arithmetic for the six probes and geometry controls."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import json,random
from exact_rotation import pair_branches,sign_at,trigrow
here=Path(__file__).resolve().parent

def dot(x,y):return x[0]*y[0]+x[1]*y[1]
def J(x):return (-x[1],x[0])
def frame(t):return ((1-t*t)/(1+t*t),2*t/(1+t*t))
def pose(q):return ((F(q['x']),F(q['y'])),(F(q['cos']),F(q['sin'])))
def gap(p,u,a,z,v,b):
 d=(z[0]-p[0],z[1]-p[1]);result=[]
 for n in (u,J(u),v,J(v)):
  result.append(abs(dot(n,d))-(a*(abs(dot(n,u))+abs(dot(n,J(u))))+b*(abs(dot(n,v))+abs(dot(n,J(v)))))/2)
 return max(result)

sac=json.loads((here/'inputs/SAC17_POSES.json').read_text());sq=[pose(q) for q in sac['squares']];a=sq[15][0];rho=F(1,10**8);side=1-9*rho
probes=[]
for j,values,bounds in [(3,[F(0),F(9,100),F(1,2)],[F(-191,200000000),F(-1,10000),F(19,100)]),(7,[F(0),F(3,4),F(1,2)],[F(-191,200000000),F(-1,1250),F(3,40)])]:
 for k,(t,bound) in enumerate(zip(values,bounds)):
  g=gap(a,frame(t),F(1),sq[j][0],sq[j][1],side)
  assert (g==bound if k==0 else g<bound if k==1 else g>bound)
  probes.append({'obstacle':j,'q':str(t),'margin':str(g),'claimed_bound':str(bound)})
assert a[0]+rho<F(501,1000)
assert F(11719,10081)-F(29,25)==F(626,252025)>0
# Direct SAT is compared to the quadratic branches over rational points;
# this tests code agreement, not the general connectedness theorem.
rng=random.Random(604);checks=0
for k in range(80):
 p=(F(rng.randrange(-10,11),5),F(rng.randrange(-10,11),5));z=(F(rng.randrange(-10,11),5),F(rng.randrange(-10,11),5));v=frame(F(rng.randrange(-20,21),21));aa=F(rng.randrange(1,7),3);bb=F(rng.randrange(1,7),3)
 branches=pair_branches(p,z,v,aa,bb)
 for m in range(17):
  t=F(m,16);u=frame(t)
  geometric=gap(p,u,aa,z,v,bb)>=0
  polynomial=any(all(sign_at(row,t)>=0 for row in branch) for branch in branches)
  assert geometric==polynomial;checks+=1
# Exact E1V graph and a maximum independent set (maximum here checked by exhaustive subsets).
e=json.loads((here/'inputs/e1v.json').read_text());p=[pose(q)[0] for q in e['squares']]
edges=[(i,j) for i,j in combinations(range(17),2) if dot((p[i][0]-p[j][0],p[i][1]-p[j][1]),(p[i][0]-p[j][0],p[i][1]-p[j][1]))<2]
assert len(edges)==28
I=(1,2,5,10,11,13,14,15)
assert all(i not in I or j not in I for i,j in edges)
assert not any(all(i not in S or j not in S for i,j in edges) for S in combinations(range(17),9))
margin=min(dot((p[i][0]-p[j][0],p[i][1]-p[j][1]),(p[i][0]-p[j][0],p[i][1]-p[j][1]))-2 for i,j in combinations(I,2)); assert margin>0
# Read the frozen rational construction; its numerical discovery is not replayed.
seven=json.loads((here/'SEVEN_NEIGHBOURS.json').read_text())
pack=[pose(q) for q in seven['squares']]
assert len(pack)==8 and all(dot(u,u)==1 for p,u in pack)
min_gap=min(gap(p,u,F(1),q,v,F(1)) for (p,u),(q,v) in combinations(pack,2))
max_radius2=max(dot(p,p) for p,u in pack[1:])
assert min_gap>0 and max_radius2<F(169,100)<2
assert str(min_gap)==seven['minimum_separation']
assert str(max_radius2)==seven['maximum_neighbour_radius_squared']
out={'six_probe_certificate':probes,'direct_quadratic_cross_checks':checks,'E1V_edges':len(edges),'E1V_maximum_independent_set':I,'independent_set_squared_distance_margin':str(margin),'seven_neighbour_minimum_gap':str(min_gap),'seven_neighbour_maximum_radius_squared':str(max_radius2),'accepted_global_bounds_changed':False}
(here/'GEOMETRY_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print('SIX PROBES, '+str(checks)+' DIRECT/QUADRATIC CONTROLS, INDEPENDENT SET, EXACT SEVEN-NEIGHBOUR PACKING: PASS')
