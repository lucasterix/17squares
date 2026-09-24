"""Exact certificate that the stronger all-chord-on-all-core-lines model fails.
Also records three fixed-centre exact pair-plus-wall rotation decisions.
These are scope controls; they are not used to establish the model witness.
"""
from check import *
import sys
d=json.loads((HERE/'WITNESS_SIMPLE.json').read_text());p=[(F(o['x']),F(o['y'])) for o in d['squares']];u=[(F(o['cos']),F(o['sin'])) for o in d['squares']];sig=F(d['sigma'])
def clip(P,n,r):
 out=[]
 for v,w in zip(P,P[1:]+P[:1]):
  a=dot(n,v)-r;b=dot(n,w)-r
  if a<=0:out.append(v)
  if a*b<0:out.append(tuple(v[k]+a/(a-b)*(w[k]-v[k]) for k in (0,1)))
 return out
# The full bodies 0 and 10 overlap on a vertical line in square 12's core strip.
vv=rectangle(p[0],u[0]);poly=[vv[0],vv[2],vv[3],vv[1]]
for n in [u[10],J(u[10]),tuple(-x for x in u[10]),tuple(-x for x in J(u[10]))]:poly=clip(poly,n,dot(n,p[10])+F(1,2))
poly=clip(poly,(1,0),p[12][0]+sig/2);poly=clip(poly,(-1,0),-p[12][0]+sig/2)
z=tuple(sum(v[k] for v in poly)/len(poly) for k in (0,1))
assert abs(z[0]-p[12][0])<sig/2
assert all(abs(dot(n,sub(z,p[i])))<F(1,2) for i in (0,10) for n in [u[i],J(u[i])])
out={'all_chord_model':'FAIL, deliberately outside the ceiling claim','interior_overlap_point':list(map(str,z)),'full_square_pair':[0,10],'core_strip_square':12,'vertical_line_x':str(z[0])}
(HERE/'STRONGER_MODEL_COUNTERCHECK.json').write_text(json.dumps(out,indent=2)+'\n')
sys.path.insert(0,str(HERE.parent/'spatial-structure-20260924'))
from exact_rotation import solve,pair_branches,containment_branches
out={}
for i,j in [(6,3),(10,0),(15,7)]:
 out[f'{i}-{j}']=solve([pair_branches(p[i],p[j],u[j]),containment_branches(p[i],F(d['L']))]);assert not out[f'{i}-{j}']['feasible']
(HERE/'PAIR_WALL_ROTATION_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n');print('Scope PASS: stronger all-chord model fails; three pair/wall rotation tests are empty.')
