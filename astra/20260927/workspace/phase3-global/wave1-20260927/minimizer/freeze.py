import json,math,hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
P=Path(__file__).resolve().parent
B=Path('/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2')
trans=B/'E/le7-transit/data/transit663.npz';bas=B/'G/g5-kkt-enum/data/basins_all.json'
d=np.load(trans); bs=json.loads(bas.read_text()); fam=[]
def q(x):return F(round(float(x)*2**30),2**30)
def box(id,group,poses,L,r,w,origin):
 sq=[]
 for x,y,theta in poses:
  th=(float(theta)+math.pi/4)%(math.pi/2)-math.pi/4
  t=q(math.tan(th/2));x=q(x);y=q(y)
  sq.append({'x':[str(x-r),str(x+r)],'y':[str(y-r),str(y+r)],'t':[str(t-w),str(t+w)]})
 fam.append({'id':id,'group':group,'L':list(map(str,L)),'sq':sq,'origin':origin})
Lmain=[F(4669,1000),F(467553,100000)]
for i in range(0,661,60):
 for tag,r,w in [('narrow',F(1,100),F(1,1000)),('wide',F(3,100),F(1,200))]:box(f'transit{i}_{tag}','primary_transit',d['X'][i],Lmain,r,w,{'file':str(trans),'index':i,'historical_L':float(d['L'][i])})
for i in range(8):box(f'basin{i}_primary','primary_basin',bs[i]['sq'],Lmain,F(1,100),F(1,500),{'file':str(bas),'index':i,'historical_L':bs[i]['L']})
for i in range(0,661,60):
 l=q(d['L'][i]);box(f'transit{i}_ownL','transit_calibration',d['X'][i],[l-F(1,100000),l+F(1,100000)],F(1,10000),F(1,100000),{'file':str(trans),'index':i,'historical_L':float(d['L'][i])})
for i in range(4):
 l=q(bs[i]['L']);box(f'basin{i}_stationary','stationary_control',bs[i]['sq'],[l-F(1,100000),l+F(1,100000)],F(1,10000),F(1,100000),{'file':str(bas),'index':i,'historical_L':bs[i]['L']})
for nrow,ncol,l,tag in [(2,2,F(2),'axis4_stationary'),(3,2,F(3),'axis6_stationary'),(2,2,F(201,100),'axis4_loose')]:
 poses=[(j+.5,i+.5,0) for i in range(nrow) for j in range(ncol)]
 if 'loose' in tag:poses=[(x+F(1,200),y+F(1,200),t) for x,y,t in poses]
 box(tag,'exact_control',poses,[l,l],F(1,100000),F(1,100000),{'exact_reference':'axis unit-square grid','L':str(l)})
assert len(fam)==51
(P/'FAMILY.json').write_text(json.dumps({'format':1,'boxes':fam},indent=2)+'\n')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(P/'FREEZE.json').write_text(json.dumps({'family_sha256':h(P/'FAMILY.json'),'task_sha256':h(P/'TASK.md'),'count':len(fam),'source_sha256':{str(trans):h(trans),str(bas):h(bas)}},indent=2)+'\n')
print('FROZEN',len(fam),h(P/'FAMILY.json'))
