"""NUMERISCH: Gewichtspool mit ganzzahligem Pricing; Float-MIP-Infeasibilität ist kein Zertifikat."""
import argparse,json,math,os,pickle,resource,subprocess,sys,time
from pathlib import Path
import numpy as np,highspy
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--rounds',type=int,default=12);ap.add_argument('--lp_budget',type=int,default=900);ap.add_argument('--resume',action='store_true');a=ap.parse_args()
 t0=time.time();c0=time.process_time();r0=resource.getrusage(resource.RUSAGE_CHILDREN);p=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index]
 fam=p['fam'];parent=p['classes'];key=f'adaptive_{a.index}';source=S/'state'/Path(p['states']['final_state']).name
 import tbnb,sysbuild
 tbnb.init_worker(str(S/'data'/('tbnb_'+fam)));edges=[0,620,1057,1495,1949,2243,2486];classes=[];groups=[]
 for k,c in enumerate(parent):
  es=[c['k0'],c['k1']] if c['name'].startswith('corner') else sorted(set([c['k0'],c['k1']]+[e for e in edges if c['k0']<e<c['k1']]))
  group=[]
  for b,(lo,hi) in enumerate(zip(es,es[1:])):group.append(len(classes));classes.append(dict(c,n=1,k0=lo,k1=hi,name=c['name']+'.b'+str(b)))
  groups.append(group)
 pool=[];events=[];previous_cpu_self=previous_cpu_children=previous_wall=0.
 if a.resume:
  old=json.load(open(S/'data'/f'{key}.json'));assert old['classes']==classes and old['groups']==groups;pool=old['pool'];events=old['events'];previous_cpu_self=old['cpu_self'];previous_cpu_children=old['cpu_children'];previous_wall=old['wall']
  for e in events:
   if 'counts' in e:
    candidate=next(w for w in pool if w['state']==e['lp']['state_out']);e['full_minimum_margin']=float(np.array(candidate['gamma'])@np.array(e['counts'])/candidate['cost']-1.)
 def add_weight(path):
  before=time.process_time();st=pickle.load(open(path,'rb'));pts=list(st['cg_orbits'])+list(st.get('new_points',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,st.get('rules',[]));w=np.asarray(st['vertex']['w']);fc=[tbnb.fclass(c,st['width']) for c in classes]
  gam=np.asarray(tbnb.class_mins_tied_grouped(fc,{i:float(v) for i,v in enumerate(w) if v>0},1,type('SW',(),dict(S=system,L=tbnb.LF))()));cost=float(system.cost@w)
  rec=dict(state=str(path),cost=cost,gamma=gam.tolist(),cpu=time.process_time()-before);pool.append(rec);print('WEIGHT '+json.dumps({k:v for k,v in rec.items() if k!='gamma'}),flush=True)
 def save(status):
  usage=resource.getrusage(resource.RUSAGE_CHILDREN);report=dict(evidence='NUMERISCH',index=a.index,node=p['node'],status=status,classes=classes,groups=groups,parent_counts=[c['n'] for c in parent],V=math.prod(math.comb(c['n']+len(g)-1,len(g)-1) for c,g in zip(parent,groups)),pool=pool,events=events,cpu_self=previous_cpu_self+time.process_time()-c0,cpu_children=previous_cpu_children+usage.ru_utime+usage.ru_stime-r0.ru_utime-r0.ru_stime,wall=previous_wall+time.time()-t0)
  path=S/'data'/f'{key}.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(report,indent=2));tmp.replace(path)
 if not a.resume:
  add_weight(source);add_weight(S/'state'/('f9_c4_F1prof_I0.pkl' if fam=='f9_c4' else 'f10_c3_Bprof_I0.pkl'));add_weight(S/'state'/f'{fam}_A{a.index}hard_I0.pkl')
 save('running')
 for it in range(len(events),a.rounds):
  h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('time_limit',30.);h.setOptionValue('mip_rel_gap',0.);N=len(classes)
  ub=np.array([float(next(c['n'] for c,g in zip(parent,groups) if j in g)) for j in range(N)]+[1.]);h.addVars(N+1,np.zeros(N+1),ub)
  h.changeColsIntegrality(N,np.arange(N,dtype=np.int32),np.array([highspy.HighsVarType.kInteger]*N));h.changeColCost(N,-1.)
  for c,g in zip(parent,groups):h.addRow(c['n'],c['n'],len(g),np.array(g,dtype=np.int32),np.ones(len(g)))
  for w in pool:
   vals=np.array(w['gamma'])/w['cost'];idx=np.arange(N+1,dtype=np.int32);h.addRow(-highspy.kHighsInf,1.+1e-5,N+1,idx,np.concatenate([vals,[1.]]))
  h.run();ms=h.getModelStatus();event=dict(iteration=it,mip_status=h.modelStatusToString(ms))
  if ms==highspy.HighsModelStatus.kInfeasible:
   events.append(event);save('numeric_mip_cover_requires_exact_replay');print('STOP '+json.dumps(event),flush=True);return
  if not h.getSolution().value_valid:events.append(event);save('pricing_unknown');return
  counts=np.rint(np.asarray(h.getSolution().col_value)[:N]).astype(int);assert all(sum(counts[g])==c['n'] for c,g in zip(parent,groups))
  scores=[float(np.asarray(w['gamma'])@counts/w['cost']-1.) for w in pool];event.update(counts=counts.tolist(),pool_best_margin=max(scores));assert max(scores)<=1.2e-5
  child=[dict(c,n=int(n)) for c,n in zip(classes,counts) if n];cp=S/'data'/f'{key}_profile_{it}.json';cp.write_text(json.dumps(child,indent=2));nid=f'A{a.index}mip{it}';log=S/'logs'/f'{nid}.log'
  cmd=[os.environ['PY'],str(S/'tools/node_init.py'),'--fam',fam,'--id',nid,'--classes',str(cp),'--from',str(source),'--all','--warm','support','--tbudget',str(a.lp_budget),'--rss_gb','6']
  with open(log,'w') as f:
   proc=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=S)
   with open(S/'own_pids.txt','a') as reg:reg.write(f'{proc.pid} A{a.index}mip{it}\n')
   code=proc.wait()
  event['exit']=code;last=next((json.loads(line[7:]) for line in reversed(log.read_text().splitlines()) if line.startswith('RESULT ')),None);event['lp']=last;events.append(event);print('PROFILE '+json.dumps(event),flush=True)
  if code or not last:save('lp_error');return
  add_weight(Path(last['state_out']));event['full_minimum_margin']=float(np.array(pool[-1]['gamma'])@counts/pool[-1]['cost']-1.);save('running')
  if event['full_minimum_margin']<=1e-5:save('unclosed_profile');print('STOP unclosed_profile',flush=True);return
 save('round_budget')
if __name__=='__main__':main()
