"""Vollständige NUMERISCHE Zählüberdeckung vorhandener Pooltabellen."""
import argparse,json,os,sys,time
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path.insert(0,str(S/'tools'))
from count_cover import comps
ap=argparse.ArgumentParser();ap.add_argument('report');ap.add_argument('--extra');ap.add_argument('--label',default='census');a=ap.parse_args();cpu=time.process_time();wall=time.time();d=json.load(open(a.report));pool=list(d['pool']);known={p['state'] for p in pool}
if a.extra and Path(a.extra).exists():
 e=json.load(open(a.extra));assert e['groups']==d['groups']
 for p in e['pool']:
  if p['state'] not in known:known.add(p['state']);pool.append(p)
per=[np.array(list(comps(n,len(g))),dtype=np.int16) for n,g in zip(d['parent_counts'],d['groups'])];best=np.full(d['V'],-np.inf);individual=[]
for p in pool:
 tot=np.zeros(1)
 for g,cp in zip(d['groups'],per):
  subtotal=cp@np.array(p['gamma'])[g]/p['cost'];tot=(tot[:,None]+subtotal[None,:]).ravel()
 tot-=1;individual.append(dict(state=p['state'],covered=int(np.count_nonzero(tot>1e-5))));np.maximum(best,tot,out=best)
 print(json.dumps(individual[-1]),flush=True)
idx=int(best.argmin());coords=np.unravel_index(idx,tuple(len(c) for c in per));counts=[0]*len(d['classes'])
for g,cp,pos in zip(d['groups'],per,coords):
 for j,n in zip(g,cp[pos]):counts[j]=int(n)
rec=dict(evidence='NUMERISCH',node=d['node'],index=d['index'],source=a.report,extra=a.extra,pool_size=len(pool),V=d['V'],covered=int(np.count_nonzero(best>1e-5)),uncovered=int(np.count_nonzero(best<=1e-5)),worst_margin=float(best[idx]),worst_counts=counts,individual=individual,cpu=time.process_time()-cpu,wall=time.time()-wall)
out=S/'data'/f"pool_{d['index']}_{a.label}.json";out.write_text(json.dumps(rec,indent=2));print('RESULT '+json.dumps({k:v for k,v in rec.items() if k!='individual'}),flush=True)
