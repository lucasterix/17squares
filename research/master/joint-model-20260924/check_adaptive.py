"""Exact all-angle wall-adaptive inner-core exclusion; proof is in the TeX."""
from check import *
d=json.loads((HERE/'WITNESS_SIMPLE.json').read_text());p=[(F(o['x']),F(o['y'])) for o in d['squares']];u=[(F(o['cos']),F(o['sin'])) for o in d['squares']]
rho=F(1,10**6);L=F(d['L']);b=1/(2*(L-p[10][1]+rho));inner=1-9*rho
A=base.rectangle(p[10],(F(1),F(0)),b,b);B=base.rectangle(p[0],u[0],inner,inner)
gap=base.separated(A,B,[(F(1),F(0)),(F(0),F(1)),u[0],base.J(u[0])]);assert gap<0
e1=json.loads((HERE.parent/'spatial-structure-20260924/inputs/e1v.json').read_text());ep=[(F(o['x']),F(o['y'])) for o in e1['squares']];eu=[(F(o['cos']),F(o['sin'])) for o in e1['squares']];EL=F(e1['L']);positive=[]
for i in d['near_indices']:
 H=min(ep[i][0],ep[i][1],EL-ep[i][0],EL-ep[i][1])+rho;bb=1/(2*H)
 C=base.rectangle(ep[i],(F(1),F(0)),bb,bb)
 for j in range(17):
  if i==j:continue
  B=base.rectangle(ep[j],eu[j],inner,inner);g=base.separated(C,B,[(F(1),F(0)),(F(0),F(1)),eu[j],base.J(eu[j])]);assert g>=0;positive.append(g)
out={'rho':str(rho),'L':str(L),'moving_square':10,'fixed_square':0,'axis_core_side':str(b),'fixed_inner_side':str(inner),'largest_separation_margin':str(gap),'no_angle_restriction':True,'other_15_squares':'unrestricted; unused','E1V_positive_pair_checks':len(positive),'E1V_minimum_gap':str(min(positive))}
(HERE/'ADAPTIVE_CORE_EXCLUSION.json').write_text(json.dumps(out,indent=2)+'\n');print('Adaptive inner cores overlap strictly:',gap)
