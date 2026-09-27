import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction as F
import sys,json,time,hashlib,resource,importlib.util
P=Path(__file__).resolve().parent

def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
base=mod('baseline_oracle',P.parent/'joint-geometry/vendor/cegar.py');basecheck=mod('baseline_checker',P.parent/'joint-geometry/vendor/check_proof.py')
new=mod('merged_oracle',P/'vendor/merged_cegar.py');newcheck=mod('merged_checker',P/'vendor/merged_check.py')
resource.setrlimit(resource.RLIMIT_CPU,(300,305));cases=json.loads((P.parent/'joint-geometry/FAMILY.json').read_text());start=time.process_time();wall=time.perf_counter()
freeze={'node_cap':512,'cases':cases,'sources':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'produce.py',P/'TASK.md',P/'vendor/merged_cegar.py',P/'vendor/merged_check.py',P.parent/'joint-geometry/vendor/cegar.py',P.parent/'joint-geometry/vendor/check_proof.py',P.parent/'joint-geometry/FAMILY.json']}}
(P/'FREEZE.json').write_text(json.dumps(freeze,indent=2)+'\n');rows=[]
with (P/'certificates.jsonl').open('w') as out:
 for idx,case in enumerate(cases):
  row={'id':case['id']};L=F(case['L']);members=[(a,tuple(map(F,b)),tuple(map(F,c))) for a,b,c in case['members']]
  for arm in (['baseline','merged'] if idx%2==0 else ['merged','baseline']):
   oracleModule,checkerModule=(base,basecheck) if arm=='baseline' else (new,newcheck);o=oracleModule.Oracle(L,node_limit=512)
   t=time.process_time();status,pf=o.solve([m[1] for m in members],[m[2] for m in members]);cost=time.process_time()-t
   result={'status':{'INF':'PENDING','FEAS':'RELAXATION_OPEN','UNK':'UNKNOWN'}[status],'solver_cpu_s':cost,'stats':o.stats};cert={'id':case['id'],'arm':arm,'kind':'OPEN'}
   if status=='INF':
    t=time.process_time()
    try:
     ck=checkerModule.Checker({'n':len(members),'L':str(L),'k':6,'T0':'4143/10000','CW':'1/10'});ck.verify_proof(pf,members)
    except Exception as e:result.update(status='CERT_REJECTED',error=str(e))
    else:
     result.update(status='EMPTY',proof_bytes=len(json.dumps(pf).encode()),leaves=ck.stats['leaves']);cert.update(kind='EMPTY',proof=pf)
    result['checker_cpu_s']=time.process_time()-t
   row[arm]=result;out.write(json.dumps(cert)+'\n');out.flush()
  rows.append(row);print(case['id'],row['baseline']['status'],row['merged']['status'],flush=True)
result={'rows':rows,'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall}
for arm in ['baseline','merged']:
 rr=[r[arm] for r in rows];result[arm]={'closed':sum(r['status']=='EMPTY' for r in rr),'open':sum(r['status']!='EMPTY' for r in rr),'cpu_s':sum(r['solver_cpu_s']+r.get('checker_cpu_s',0) for r in rr),'solver_cpu_s':sum(r['solver_cpu_s'] for r in rr),'check_cpu_s':sum(r.get('checker_cpu_s',0) for r in rr),'inner_nodes':sum(r['stats']['inner_nodes'] for r in rr),'proof_bytes':sum(r.get('proof_bytes',0) for r in rr)}
result['new_closed']=[r['id'] for r in rows if r['merged']['status']=='EMPTY' and r['baseline']['status']!='EMPTY'];result['lost_closed']=[r['id'] for r in rows if r['baseline']['status']=='EMPTY' and r['merged']['status']!='EMPTY']
(P/'PRODUCTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
