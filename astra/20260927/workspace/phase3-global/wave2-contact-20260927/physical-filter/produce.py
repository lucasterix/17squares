import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='1'
import json,time,resource,math
import numpy as np
from scipy.optimize import linprog
from core import P,F,prepare,load,verify,binding
resource.setrlimit(resource.RLIMIT_CPU,(850,860))
start=time.process_time();wall=time.monotonic();boxes=load();records=[];metrics=[]

def solve(model,box,stage):
    begin=time.process_time();d=3*len(box['sq']);rows=model[stage]
    cert={'id':box['id'],'stage':stage,'kind':'OPEN','binding':binding(box)}
    if model['base']['kind']=='EMPTY':return dict(cert,kind='EMPTY'),{'cpu_s':time.process_time()-begin,'lp_cpu_s':0,'exact_cpu_s':0,'rows':len(rows)}
    if time.process_time()-start>790:return cert,{'cpu_s':time.process_time()-begin,'lp_cpu_s':0,'exact_cpu_s':0,'rows':len(rows),'budget_unexplored':True}
    A=[];rhs=[]
    for desc,g in rows:
        a=np.zeros(2*d+1);a[-1]=1
        for k,z in g.items():
            if k<d:a[k]=-float(z.lo);a[d+k]=float(z.hi)
        A.append(a);rhs.append(-float(g[d].hi) if d in g else 0.)
    for k in range(d):
        a=np.zeros(2*d+1);a[k]=a[d+k]=1;A.append(a);rhs.append(20.)
    objective=np.zeros(2*d+1);objective[-1]=-1
    t=time.process_time();ans=linprog(objective,A_ub=np.array(A),b_ub=np.array(rhs),bounds=[(0,None)]*(2*d)+[(-100,100)],method='highs',options={'threads':1})
    lp=time.process_time()-t;exact=0.;attempts=[]
    if ans.success and ans.x[-1]>=-1e-7:
        vv=[float(ans.x[k]-ans.x[d+k]) for k in range(d)]
        candidates=[[F(round(x*(1<<bits)),1<<bits) for x in vv]+[F(-1)] for bits in (24,32,40)]
        candidates.append([F(x).limit_denominator(10**6) for x in vv]+[F(-1)])
        for v in candidates:
            c={**cert,'kind':'NO_MINIMIZER_CONE','v':list(map(str,v))};t=time.process_time();ok,detail=verify(model,box,c);exact+=time.process_time()-t;attempts.append({'ok':ok,'detail':detail})
            if ok:cert=c;break
    return cert,{'cpu_s':time.process_time()-begin,'lp_cpu_s':lp,'exact_cpu_s':exact,'rows':len(rows),'lp_status':int(ans.status),'float_margin':float(ans.x[-1]) if ans.success else None,'attempts':attempts}

for i,box in enumerate(boxes):
    t=time.process_time();model=prepare(box);result={'id':box['id'],'group':box['group'],'geometry_cpu_s':model['geometry_cpu_s'],'filter_cpu_s':model['filter_cpu_s'],'old_rows':len(model['old_union']),'physical_rows':len(model['physical']),'removed_rows':model['removed'],'wall_rows':sum(d[0]=='wall' for d,_ in model['old_union']),'stages':{}}
    for stage in (('old_union','physical') if i%2==0 else ('physical','old_union')):
        c,m=solve(model,box,stage);records.append(c);result['stages'][stage]={'kind':c['kind'],**m}
    result['total_cpu_s']=time.process_time()-t;metrics.append(result)
    (P/'certificates.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in records))
    print(json.dumps({'id':box['id'],'rows':[result['old_rows'],result['physical_rows']],'result':{k:v['kind'] for k,v in result['stages'].items()},'cpu_s':result['total_cpu_s']}),flush=True)
summary={}
for stage in ('old_union','physical'):
    rr=[r for r in metrics if r['group'].startswith('primary')]
    summary[stage]={'primary_total':len(rr),'no_minimizer':sum(r['stages'][stage]['kind']=='NO_MINIMIZER_CONE' for r in rr),'empty':sum(r['stages'][stage]['kind']=='EMPTY' for r in rr),'open':sum(r['stages'][stage]['kind']=='OPEN' for r in rr),'stage_cpu_s':sum(r['stages'][stage]['cpu_s'] for r in metrics)}
out={'cpu_s':time.process_time()-start,'wall_s':time.monotonic()-wall,'summary':summary,'boxes':len(metrics),'results':metrics,'scope':'Frozen32primary boxes plus7 controls; no global coverage claim','maxrss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
(P/'PRODUCTION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))
