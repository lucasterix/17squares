import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction as F
import sys,json,time,hashlib,resource
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'vendor'))
from cegar import Oracle
from check_proof import Checker
resource.setrlimit(resource.RLIMIT_CPU,(300,305))
A=F(4143,10000)
boxes=json.loads((P.parent/'physical-filter/FAMILY.json').read_text())['boxes'][:32]
cases=[]
for b in boxes:
    cases.append({'id':b['id'],'scope':'primary full box; L upper endpoint monotone containment','L':b['L'][1],'members':[[i,q['x']+q['y'],q['t']] for i,q in enumerate(b['sq'])]})
original=P.parents[1]/'global-resolution-20260927/cluster-barrier/arity15/FAMILY.json'
f=json.loads(original.read_text());edges=list(map(F,f['angle_edges']))
cases.append({'id':'coarse17_full_classes','scope':'complete registered 17er coarse pose domain, not universal root','L':f['L'],'members':[[q['tile'],q['box'],[str(edges[q['angle_class']]),str(edges[q['angle_class']+1])]] for q in f['family']]})
(P/'FAMILY.json').write_text(json.dumps(cases,indent=2)+'\n')
(P/'FREEZE.json').write_text(json.dumps({'sources':{str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'produce.py',P/'FAMILY.json',P/'TASK.md',P/'vendor/cegar.py',P/'vendor/check_proof.py']},'node_cap':512},indent=2)+'\n')
start=time.process_time();wall=time.perf_counter();results=[]
with (P/'certificates.jsonl').open('w') as out:
    for case in cases:
        t=time.process_time();L=F(case['L']);mem=[(a,tuple(map(F,b)),tuple(map(F,c))) for a,b,c in case['members']]
        oracle=Oracle(L,node_limit=512);status,payload=oracle.solve([m[1] for m in mem],[m[2] for m in mem]);solve=time.process_time()-t
        rec={'id':case['id'],'status':{'INF':'CERT_PENDING','FEAS':'RELAXATION_OPEN','UNK':'UNKNOWN'}[status],'solver_cpu_s':solve,'stats':oracle.stats}
        cert={'id':case['id'],'kind':'OPEN'}
        if status=='INF':
            t=time.process_time()
            try:
                ck=Checker({'n':len(mem),'L':str(L),'k':6,'T0':str(A),'CW':'1/10'});ck.verify_proof(payload,mem)
            except Exception as e:rec['status']='CERT_REJECTED';rec['error']=str(e)
            else:
                rec['status']='EMPTY';cert={'id':case['id'],'kind':'EMPTY','proof':payload};rec['proof_bytes']=len(json.dumps(payload).encode());rec['checker_stats']={k:str(v) if isinstance(v,F) else v for k,v in ck.stats.items()}
            rec['check_cpu_s']=time.process_time()-t
        elif status=='FEAS':cert['outer_relaxation_positions_float']=payload
        out.write(json.dumps(cert)+'\n');out.flush();results.append(rec);print(case['id'],rec['status'],round(solve,5),flush=True)
    r={'results':results,'primary_closed':sum(q['status']=='EMPTY' for q in results[:32]),'primary_count':32,'coarse17_status':results[-1]['status'],'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,'global_bound_claimed':False}
(P/'PRODUCTION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['primary_closed','primary_count','coarse17_status','cpu_s','wall_s']},indent=2))
