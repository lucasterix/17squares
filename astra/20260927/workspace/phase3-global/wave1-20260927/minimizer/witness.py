from fractions import Fraction as F
from pathlib import Path
import json,time
from checker import geom
P=Path(__file__).resolve().parent;t0=time.process_time();w0=time.monotonic()
fam=json.loads((P/'FAMILY.json').read_text())['boxes'];ws=[];recs=[]
for b in fam:
 if b['group']!='transit_calibration':continue
 trials=[]
 for eps in [F(0),F(1,10**9),F(1,10**8),F(1,10**7),F(1,10**6),F(2,10**6)]:
  sq=[];contained=True
  for q in b['sq']:
   qq={}
   for k in ['x','y','t']:
    lo,hi=map(F,q[k]);v=(lo+hi)/2
    if k!='t':v*=1+eps
    if not lo<=v<=hi:contained=False
    qq[k]=[str(v),str(v)]
   sq.append(qq)
  pt={'id':b['id'],'L':[b['L'][1]]*2,'sq':sq}
  if not contained:trials.append({'eps':str(eps),'valid':False,'reason':'outside'});continue
  base,_=geom(pt);valid=base['kind']!='EMPTY';trials.append({'eps':str(eps),'valid':valid})
  if valid:
   ws.append({'id':b['id'],'point':pt,'epsilon':str(eps)});break
 recs.append({'id':b['id'],'found':trials[-1]['valid'],'trials':trials})
(P/'packing_witnesses.json').write_text(json.dumps(ws,indent=2)+'\n')
r={'count':len(ws),'family':12,'records':recs,'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0};(P/'WITNESS_METRICS.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['count','family','cpu_s','wall_s']}))
