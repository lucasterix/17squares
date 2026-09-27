import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction as F
import sys,json,time,hashlib,resource,importlib.util,collections
P=Path(__file__).resolve().parent

def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
engine=mod('refine_engine',P.parent/'arc-merge/vendor/merged_cegar.py');checker=mod('refine_check',P.parent/'arc-merge/vendor/merged_check.py')
resource.setrlimit(resource.RLIMIT_CPU,(240,245))
frozen=json.loads((P.parent/'arc-merge/FREEZE.json').read_text());r=json.loads((P.parent/'arc-merge/PRODUCTION.json').read_text());ids=[x['id'] for x in r['rows'] if x['merged']['status']!='EMPTY'];cases=[x for x in frozen['cases'] if x['id'] in ids]
freeze={'cases':cases,'outer_node_cap':127,'inner_node_cap':2048,'total_cpu_budget_s':180,'sources':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'produce.py',P/'TASK.md',P.parent/'arc-merge/FREEZE.json',P.parent/'arc-merge/PRODUCTION.json',P.parent/'arc-merge/vendor/merged_cegar.py',P.parent/'arc-merge/vendor/merged_check.py']}}
(P/'FREEZE.json').write_text(json.dumps(freeze,indent=2)+'\n');start=time.process_time();wall=time.perf_counter();results=[]
for case in cases:
 t0=time.process_time();L=F(case['L']);nodes=[{'id':0,'parent':None,'members':case['members'],'status':'PENDING'}];queue=collections.deque([0]);steps=0;solvertime=checktime=0;nlp=0
 while queue and steps<127 and time.process_time()-start<180:
  idx=queue.popleft();nd=nodes[idx];mem=[(a,tuple(map(F,b)),tuple(map(F,c))) for a,b,c in nd['members']];o=engine.Oracle(L,node_limit=2048)
  t=time.process_time();st,data=o.solve([m[1] for m in mem],[m[2] for m in mem]);solvertime+=time.process_time()-t;steps+=1;nlp+=o.stats['lp']
  nd['oracle_status']=st;nd['oracle_nodes']=o.stats['inner_nodes']
  if st=='INF':
   t=time.process_time()
   try:
    ck=checker.Checker({'n':len(mem),'L':str(L),'k':6,'T0':'4143/10000','CW':'1/10'});ck.verify_proof(data,mem)
   except Exception as e:nd['status']='CERT_REJECTED';nd['error']=str(e)
   else:nd['status']='EMPTY';nd['proof']=data
   checktime+=time.process_time()-t;continue
  cand=list(range(len(mem)))
  if st=='FEAS':
   bad=engine.real_violations(data,[float((m[2][0]+m[2][1])/2) for m in mem],float(L),len(mem))
   if bad:
    _,sq=max(bad,key=lambda z:z[0]);cand=list(sq)
   else:
    nd['status']='FLOAT_PACKING_CANDIDATE';nd['positions_float']=data;continue
  k=max(cand,key=lambda k:mem[k][2][1]-mem[k][2][0]);a,b=mem[k][2]
  if a==b:nd['status']='OPEN_POINT_ANGLES';continue
  mid=(a+b)/2;nd['status']='SPLIT';nd['square_index']=k;nd['mid']=str(mid);nd['children']=[]
  for u,v in [(a,mid),(mid,b)]:
   child=json.loads(json.dumps(nd['members']));child[k][2]=[str(u),str(v)];cid=len(nodes);nodes.append({'id':cid,'parent':idx,'members':child,'status':'PENDING'});queue.append(cid);nd['children'].append(cid)
 for idx in queue:nodes[idx]['status']='OPEN_BUDGET'
 closed=all(nd['status'] in ('SPLIT','EMPTY') for nd in nodes)
 result={'id':case['id'],'L':str(L),'closed':closed,'processed':steps,'total_nodes':len(nodes),'empty_leaves':sum(x['status']=='EMPTY' for x in nodes),'open_leaves':sum(x['status'] not in ('SPLIT','EMPTY') for x in nodes),'solver_cpu_s':solvertime,'checker_cpu_s':checktime,'cpu_s':time.process_time()-t0,'LP_calls':nlp,'nodes':nodes}
 (P/(case['id']+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n');brief={k:v for k,v in result.items() if k!='nodes'};results.append(brief);print(json.dumps(brief),flush=True)
r={'results':results,'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,'complete_original_boxes_closed':sum(x['closed'] for x in results),'original_boxes':len(cases),'global_bound_claimed':False}
(P/'PRODUCTION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='results'},indent=2))
