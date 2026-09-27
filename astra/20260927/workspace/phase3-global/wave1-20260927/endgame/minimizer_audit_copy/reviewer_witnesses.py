"""Independent exact four-axis SAT check of retained rational packings."""
import json,time
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent;start=time.process_time();fam={b['id']:b for b in json.loads((P/'FAMILY.json').read_text())['boxes']};ws=json.loads((P/'packing_witnesses.json').read_text());out=[]
def dot(x,y):return sum(a*b for a,b in zip(x,y))
for w in ws:
 box=fam[w['id']];p=w['point'];assert len(p['sq'])==17 and box['group']=='transit_calibration';L=F(p['L'][0]);assert p['L'][0]==p['L'][1] and F(box['L'][0])<=L<=F(box['L'][1]);assert L>F(4675530093604551,10**15)
 centers=[];axes=[];wall=[]
 for sq,q in zip(p['sq'],box['sq']):
  z={}
  for k in ('x','y','t'):
   assert sq[k][0]==sq[k][1];z[k]=F(sq[k][0]);assert F(q[k][0])<=z[k]<=F(q[k][1])
  t=z['t'];c=(1-t*t)/(1+t*t);s=2*t/(1+t*t);assert c*c+s*s==1
  h=(abs(c)+abs(s))/2;wall.extend([z['x']-h,z['y']-h,L-z['x']-h,L-z['y']-h]);centers.append((z['x'],z['y']));axes.append(((c,s),(-s,c)))
 assert min(wall)>=0
 gaps=[]
 for i in range(17):
  for j in range(i+1,17):
   d=tuple(centers[j][k]-centers[i][k] for k in (0,1));vals=[]
   for a in axes[i]+axes[j]:
    radius=sum(abs(dot(v,a)) for v in axes[i]+axes[j])/2;vals.append(abs(dot(d,a))-radius)
   gap=max(vals);assert gap>=0,(w['id'],i,j,gap);gaps.append(gap)
 out.append({'id':w['id'],'valid_17_square_packing':True,'inside_source_box':True,'L':str(L),'L_above_UHI':True,'minimum_pair_SAT_slack':str(min(gaps)),'minimum_wall_slack':str(min(wall))})
assert len(out)==12 and len({x['id'] for x in out})==12
r={'status':'PASS_INDEPENDENT_RATIONAL_17_SQUARE_WITNESSES','count':12,'cpu_s':time.process_time()-start,'records':out};(P/'REVIEWER_WITNESSES.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:r[k] for k in ('status','count','cpu_s')}))
