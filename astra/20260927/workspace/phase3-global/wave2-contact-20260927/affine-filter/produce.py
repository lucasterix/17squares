import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from core import *
import time,resource
import numpy as np
from scipy.optimize import linprog
resource.setrlimit(resource.RLIMIT_CPU,(300,305))

def design(n,rows):
    abskeys={}
    for row in rows:
        for c,expr in row['terms']:
            if c.lo!=c.hi:
                key=tuple(sorted(expr.items()));abskeys.setdefault(key,3*n+len(abskeys))
    eta=3*n+len(abskeys);nv=eta+1;A=[];b=[]
    for key,idx in abskeys.items():
        for s in [-1,1]:
            r=[0.0]*nv
            for j,k in key:r[j]=s*k
            r[idx]=-1;A.append(r);b.append(0.0)
    for row in rows:
        r=[0.0]*nv;r[eta]=1.0
        for c,expr in row['terms']:
            mid=(c.lo+c.hi)/2;rad=(c.hi-c.lo)/2
            for j,k in expr.items():r[j]-=float(mid)*k
            if rad:r[abskeys[tuple(sorted(expr.items()))]]+=float(rad)
        A.append(r);b.append(float(row['constant']))
    obj=[0.0]*nv;obj[-1]=-1
    ans=linprog(obj,A_ub=np.array(A),b_ub=np.array(b),bounds=[(-20,20)]*(3*n)+[(0,None)]*len(abskeys)+[(None,None)],method='highs',options={'threads':1})
    return ans,{'variables':nv,'constraints':len(A)}

start=time.process_time();wall=time.perf_counter();boxes=phys.load()
freeze={'family_sha256':hashlib.sha256((P.parent/'physical-filter/FAMILY.json').read_bytes()).hexdigest(),'physical_core_sha256':hashlib.sha256((P.parent/'physical-filter/core.py').read_bytes()).hexdigest(),'core_sha256':hashlib.sha256((P/'core.py').read_bytes()).hexdigest(),'ids':[b['id'] for b in boxes]}
(P/'FREEZE.json').write_text(json.dumps(freeze,indent=2)+'\n')
results=[]
with (P/'certificates.jsonl').open('w') as out:
    for box in boxes:
        t=time.process_time();model,rows,removed=features(box);geomtime=time.process_time()-t
        cert={'id':box['id'],'kind':'OPEN'};lp={};lp_time=0;verify_time=0
        if model['base']['kind']=='EMPTY':cert['kind']='EMPTY'
        else:
            t=time.process_time();ans,sz=design(len(box['sq']),rows);lp_time=time.process_time()-t;lp={**sz,'solver_status':int(ans.status),'margin_float':float(ans.x[-1]) if ans.success else None}
            if ans.success and ans.x[-1]>-1e-8:
                for bits in [16,24,32,40]:
                    v=[F(round(float(x)*(1<<bits)),1<<bits) for x in ans.x[:3*len(box['sq'])]]
                    candidate={'id':box['id'],'kind':'NO_MINIMIZER_AFFINE','delta_L':'-1','coefficients':list(map(str,v))}
                    t=time.process_time();ok,detail=verify(box,candidate);verify_time+=time.process_time()-t
                    if ok:cert=candidate;break
        out.write(json.dumps(cert)+'\n');out.flush()
        result={'id':box['id'],'kind':cert['kind'],'physical_rows':len(rows),'M_removed':len(removed),'geometry_cpu_s':geomtime,'LP_cpu_s':lp_time,'verify_cpu_s':verify_time,'lp':lp};results.append(result)
        print(box['id'],cert['kind'],lp.get('margin_float'),flush=True)
r={'results':results,'total_cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,'primary_closed':sum(x['kind']!='OPEN' for x in results[:32]),'primary_count':32,'controls':results[32:],'scope':'registered physical affine field; not global proof or direct descent'}
(P/'PRODUCTION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['total_cpu_s','wall_s','primary_closed','primary_count']},indent=2))
