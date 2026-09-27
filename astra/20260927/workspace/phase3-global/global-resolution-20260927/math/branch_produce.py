import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import json,time,resource
import numpy as np
from scipy.optimize import linprog
from branch_core import P,F,load,make,active_rows,verify,key

resource.setrlimit(resource.RLIMIT_CPU,(620,625))
t0,w0=time.process_time(),time.monotonic(); boxes,duals=load()
out=[]; summaries=[]
for dual in duals:
    tc=time.process_time();box=boxes[dual['id']];model=make(box,dual)
    d=3*len(box['sq']); closed=0; recs=[]
    for branch in model['branches']:
        cert={'id':box['id'],'branch':[list(x) for x in branch],'kind':'OPEN'}
        detail={'id':box['id'],'branch':key(branch)}
        if time.process_time()-t0<590:
            rows=active_rows(model,branch);A=[];rhs=[]
            for desc,g in rows:
                a=np.zeros(2*d+1);a[-1]=1
                for k,z in g.items():
                    if k<d:a[k]=-float(z.lo);a[d+k]=float(z.hi)
                A.append(a);rhs.append(-float(g[d].hi) if d in g else 0.)
            for k in range(d):
                a=np.zeros(2*d+1);a[k]=a[d+k]=1;A.append(a);rhs.append(20.)
            c=np.zeros(2*d+1);c[-1]=-1
            ts=time.process_time()
            r=linprog(c,A_ub=np.asarray(A),b_ub=rhs,bounds=[(0,None)]*(2*d)+[(-100,100)],method='highs')
            detail.update(lp_cpu_s=time.process_time()-ts,rows=len(rows),lp_status=int(r.status),
                          float_margin=float(r.x[-1]) if r.success else None)
            if r.success and r.x[-1]>1e-8:
                v=[F(round(float(r.x[k]-r.x[d+k])*2**24),2**24) for k in range(d)]+[F(-1)]
                candidate={**cert,'kind':'NO_MINIMIZER_BRANCH','v':list(map(str,v))}
                ok,check=verify(model,branch,candidate,len(box['sq']))
                detail['exact_check']=check
                if ok:cert=candidate;closed+=1
        else:detail['budget_unexplored']=True
        detail['kind']=cert['kind'];out.append(cert);recs.append(detail)
    summary={'id':box['id'],'L':box['L'],'split_pairs':model['pairs'],
        'choices':model['choices'],'branch_count':len(model['branches']),
        'closed_branches':closed,'open_branches':len(model['branches'])-closed,
        'fully_closed':closed==len(model['branches']) and bool(model['branches']),
        'cpu_s':time.process_time()-tc,'branches':recs}
    summaries.append(summary)
    (P/'branch_certificates.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in out))
    print(json.dumps({k:summary[k] for k in ['id','branch_count','closed_branches','open_branches','fully_closed','cpu_s']}),flush=True)
result={'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,
    'boxes':len(summaries),'fully_closed_boxes':sum(s['fully_closed'] for s in summaries),
    'total_branches':len(out),'closed_branches':sum(c['kind']=='NO_MINIMIZER_BRANCH' for c in out),
    'maxrss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'results':summaries}
(P/'BRANCH_PRODUCTION.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['cpu_s','wall_s','boxes','fully_closed_boxes','total_branches','closed_branches']}))
