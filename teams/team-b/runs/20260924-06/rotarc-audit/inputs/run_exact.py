from pathlib import Path
from fractions import Fraction as F
import json,itertools,random
from exact_rotation import *
root=Path(__file__).resolve().parents[3]
here=Path(__file__).resolve().parent
sac=json.loads((here/'inputs/SAC17_POSES.json').read_text())
e1=json.loads((here/'inputs/e1v.json').read_text())
squares=[square_data(q) for q in sac['squares']]; a=squares[15][0]; L=F(sac['L']);rho=F(1,10**8)
results={}
for shrink in [False,True]:
    side=1-9*rho if shrink else F(1)
    factors=[pair_branches(a,squares[j][0],squares[j][1],obstacle_side=side) for j in (3,7)]
    for j,f in zip((3,7),factors):
        r=solve([f]); assert r['circle_components']<=1
        results[f'pair_{j}_'+str(shrink)]=r
    results['two_obstacles_'+str(shrink)]=solve(factors)
    margin=min(a[0],a[1],L-a[0],L-a[1])+(rho if shrink else 0)
    wall=[[trigrow(F(-1,2),F(-1,2),margin)]]
    r=solve(factors+[wall]); assert not r['feasible']
    results['with_walls_'+str(shrink)]=r
# Legal seventeen-square packing: every exact one-square decision must retain
# the prescribed pose, and an independent exact reconstruction for near-axis stars.
p=[square_data(q) for q in e1['squares']]
for i in sac['near_indices']:
    factors=[pair_branches(p[i][0],p[j][0],p[j][1]) for j in range(17) if j!=i]
    factors.append(containment_branches(p[i][0],L))
    r=solve(factors); assert r['feasible']
    results['legal_star_'+str(i)]={k:r[k] for k in ('feasible','circle_components','event_count','witness')}
# Contact, empty/full and chart-wrapping controls.
for name,centre,frame,expected in [
 ('overlap',(F(0),F(0)),(F(1),F(0)),False),
 ('far',(F(2),F(0)),(F(1),F(0)),True),
 ('exact_edge_contact',(F(1),F(0)),(F(1),F(0)),True),
 ('diagonal',(F(9,10),F(9,10)),(F(1),F(0)),True)]:
    r=solve([pair_branches((F(0),F(0)),centre,frame)])
    assert r['feasible']==expected and r['circle_components']<=1
    results[name]=r
# Rational inputs across all quadrants and different sides, used as finite
# controls only. The arc theorem itself is proved analytically.
rng=random.Random(24601)
for k in range(60):
    t=F(rng.randrange(-8,9),9); u=((1-t*t)/(1+t*t),2*t/(1+t*t))
    c=(F(rng.randrange(-20,21),10),F(rng.randrange(-20,21),10))
    r=solve([pair_branches((F(0),F(0)),c,u,moving_side=F(rng.randrange(1,5),3),obstacle_side=F(rng.randrange(1,5),3))])
    assert r['circle_components']<=1
results['rational_arc_controls']=60
(here/'EXACT_ROTATION_RESULTS.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({k:v if not isinstance(v,dict) else {z:v[z] for z in ('feasible','circle_components','event_count') if z in v} for k,v in results.items()},indent=2))
