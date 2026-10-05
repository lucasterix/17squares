"""Gemeinsame vollständige NUMERISCHE Poolzählung; Zertifikate separat."""
import argparse,json,os,pickle,sys,time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from count_cover import comps
ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--label',default='final');a=ap.parse_args();start=time.process_time();wall=time.time();d=json.load(open(S/'data'/f'adaptive_{a.index}.json'));classes=d['classes'];groups=d['groups'];pool=[];known=set()
def shape(c):return tuple(str(F(v)) for v in c['box']),c['k0'],c['k1']
target=[shape(c) for c in classes]
for p in [S/'data'/f'adaptive_{a.index}.json']+sorted((S/'data').glob(f'persistent_{a.index}*.json')):
 dd=json.load(open(p))
 if [shape(c) for c in dd['classes']]!=target:continue
 for rec in dd['pool']:
  if rec['state'] not in known and rec['cost']>0 and np.all(np.isfinite(rec['gamma'])):pool.append(rec);known.add(rec['state'])
import tbnb,sysbuild
pilot=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index];tbnb.init_worker(str(S/'data'/('tbnb_'+pilot['fam'])))
for path in sorted((S/'data').glob(f'robust_{a.index}_*.json')):
 r=json.load(open(path));state=r['state']
 if state in known:continue
 cpu=time.process_time();st=pickle.load(open(state,'rb'));system,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st.get('rules',[]));w=np.asarray(st['vertex']['w']);C=float(system.cost@w)
 if C<=0:continue
 mapping={shape(c):i for i,c in enumerate(st['classes'])}
 if all(t in mapping for t in target):gamma=[float(st['vertex']['G'][mapping[t]]) for t in target]
 else:
  fc=[tbnb.fclass(c,st['width']) for c in classes];gamma=tbnb.class_mins_tied_grouped(fc,{i:float(v) for i,v in enumerate(w) if v>0},1,type('SW',(),dict(S=system,L=tbnb.LF))())
 assert np.all(np.isfinite(gamma));rec=dict(state=state,cost=C,gamma=list(gamma),cpu=time.process_time()-cpu);pool.append(rec);known.add(state);print('MIN '+json.dumps({k:v for k,v in rec.items() if k!='gamma'}),flush=True)
per=[np.array(list(comps(n,len(g))),dtype=np.int16) for n,g in zip(d['parent_counts'],groups)];best=np.full(d['V'],-np.inf);individual=[]
for rec in pool:
 tot=np.zeros(1)
 for cp,g in zip(per,groups):tot=(tot[:,None]+(cp@np.array(rec['gamma'])[g]/rec['cost'])[None,:]).ravel()
 tot-=1;covered=int(np.count_nonzero(tot>1e-5));np.maximum(best,tot,out=best);individual.append(dict(state=rec['state'],covered=covered));print('COVER '+json.dumps(individual[-1]),flush=True)
i=int(best.argmin());coords=np.unravel_index(i,tuple(len(c) for c in per));counts=[0]*len(classes)
for g,cp,pos in zip(groups,per,coords):
 for j,n in zip(g,cp[pos]):counts[j]=int(n)
out=dict(evidence='NUMERISCH',index=a.index,node=d['node'],classes=classes,groups=groups,parent_counts=d['parent_counts'],V=d['V'],covered=int(np.count_nonzero(best>1e-5)),remaining=int(np.count_nonzero(best<=1e-5)),full_node_closed=bool(np.all(best>1e-5)),worst_margin=float(best[i]),worst_counts=counts,pool_size=len(pool),individual=individual,pool=pool,cpu=time.process_time()-start,wall=time.time()-wall);p=S/'data'/f'final_census_{a.index}_{a.label}.json';p.write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ('classes','groups','pool','individual')}),flush=True)
