import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import time,json,hashlib,resource,sys
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from checker import geom,verify
P=Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_CPU,(1800,1805))
t0=time.process_time();w0=time.monotonic()
fam=json.loads((P/'FAMILY.json').read_text());assert hashlib.sha256((P/'FAMILY.json').read_bytes()).hexdigest()==json.loads((P/'FREEZE.json').read_text())['family_sha256']
records=[]
with (P/'certificates.jsonl').open('w') as out:
 for box in fam['boxes']:
  tc=time.process_time();wc=time.monotonic();base,rows=geom(box);tb=time.process_time()-tc
  rec={'id':box['id'],'group':box['group'],'baseline':base['kind'],'baseline_cpu_s':tb,'counts':base['counts']}
  cert={'id':box['id'],'kind':'OPEN'}
  if base['kind']=='EMPTY':cert={'id':box['id'],**base}
  else:
   d=3*len(box['sq']);m=len(rows);A=[];rhs=[]
   for desc,g in rows:
    a=np.zeros(2*d+1);a[-1]=1
    for k,ival in g.items():
     if k<d:a[k]=-float(ival.lo);a[d+k]=float(ival.hi)
    A.append(a);rhs.append(-float(g[d].hi) if d in g else 0.)
   for k in range(d):
    a=np.zeros(2*d+1);a[k]=a[d+k]=1;A.append(a);rhs.append(20.)
   c=np.zeros(2*d+1);c[-1]=-1
   ts=time.process_time();r=linprog(c,A_ub=np.asarray(A),b_ub=rhs,bounds=[(0,None)]*(2*d)+[(-100,100)],method='highs');rec['solver_cpu_s']=time.process_time()-ts;rec['lp_status']=int(r.status);rec['float_robust_margin']=float(r.x[-1]) if r.success else None
   if r.success and r.x[-1]>1e-8:
    v=[F(round(float(r.x[k]-r.x[d+k])*2**24),2**24) for k in range(d)]+[F(-1)]
    candidate={'id':box['id'],'kind':'NO_MINIMIZER','v':list(map(str,v))}
    ok,detail=verify(box,candidate)
    if ok:cert=candidate;rec['exact_margin']=detail['margin']
    else:rec['candidate_rejected']=detail
  rec['kind']=cert['kind'];rec['cpu_s']=time.process_time()-tc;rec['wall_s']=time.monotonic()-wc
  out.write(json.dumps(cert)+'\n');out.flush();records.append(rec)
  print(json.dumps({'id':rec['id'],'kind':rec['kind'],'baseline':rec['baseline'],'rows':rec['counts'].get('protected_rows',0),'margin':rec.get('float_robust_margin'),'cpu_s':rec['cpu_s']}),flush=True)
res={'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,'family_count':len(fam['boxes']),'finished_count':len(records),'records':records,'maxrss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
(P/'production.json').write_text(json.dumps(res,indent=2)+'\n')
print('DONE',res['cpu_s'],res['wall_s'])
