"""NUMERISCH: lokales Nachbarschafts-LP; alle Platzierungszeilen werden separiert.
Kein geometrischer Satz wird vorausgesetzt. Ausschluss nur durch nachgerechnete Minima.
"""
import argparse,json,math,os,pickle,sys,time
from pathlib import Path
import numpy as np, highspy
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--seed',required=True);ap.add_argument('--label',default='robust');ap.add_argument('--budget',type=float,default=900);ap.add_argument('--radius',type=int,default=1);ap.add_argument('--warm-state');ap.add_argument('--support',action='store_true');ap.add_argument('--band6',action='store_true');ap.add_argument('--uniform8',action='store_true');ap.add_argument('--centroid',action='store_true');ap.add_argument('--centroid-shift',type=int,default=0);a=ap.parse_args()
 cpu=time.process_time();wall=time.time();p=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index]
 fam=p['fam'];parent=p['classes'];source=pickle.load(open(S/'state'/Path(p['states']['final_state']).name,'rb'));seed=pickle.load(open(S/'state'/a.seed,'rb'))
 import tbnb,sysbuild,capped_lp
 from tied_lp import TiedCappedLP
 tbnb.init_worker(str(S/'data'/('tbnb_'+fam)));edges=[0,620,1057,1495,1949,2243,2486] if a.band6 else [0,620,1949,2243,2486];classes=[];groups=[]
 if a.uniform8:edges=[0,419,843,1275,1720,2183,2486]
 for c in parent:
  group=[];es=[c['k0'],c['k1']] if c['name'].startswith('corner') else [v for v in edges if c['k0']<=v<=c['k1']]
  for b,(lo,hi) in enumerate(zip(es,es[1:])):
   n=0
   for sc in seed['classes']:
    if sc['name'].split('.b')[0]==c['name']:
     if c['name'].startswith('corner') or lo<=sc['k0']<hi:n+=sc['n']
   if a.centroid:
    m=len(es)-1;n=c['n']//m+int((b-a.centroid_shift)%m<c['n']%m)
   group.append(len(classes));classes.append(dict(c,n=n,k0=lo,k1=hi,name=c['name']+'.p'+str(b)))
  assert sum(classes[j]['n'] for j in group)==c['n'];groups.append(group)
 order=sorted(range(len(classes)),key=lambda j:(classes[j]['name'].startswith('corner'),-classes[j]['n']));inverse={j:i for i,j in enumerate(order)}
 cls=[classes[j] for j in order];fcs=[tbnb.fclass(c,source['width']) for c in cls];counts=np.array([c['n'] for c in cls],dtype=np.int32);neighbors=[counts.copy()]
 visited={tuple(counts)};front=[counts.copy()]
 for level in range(a.radius):
  new=[]
  for old in front:
   for group in groups:
    for j in group:
     if not old[inverse[j]]:continue
     for k in group:
      if k==j:continue
      v=old.copy();v[inverse[j]]-=1;v[inverse[k]]+=1;key=tuple(v)
      if key not in visited:visited.add(key);new.append(v);neighbors.append(v)
  front=new
 pts=list(source['cg_orbits'])+list(source.get('new_points',[]));rules=list(source.get('rules',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules)
 lp=TiedCappedLP(system,tbnb.LF,fcs,cap=120,wmax=2);placement_rows=[]
 def add(batch):
  for ci,p0,b0 in batch:
   placement_rows.append(lp.h.getNumRow());lp.add_row(ci,p0,b0)
 fbo=[tbnb.fbox(c) for c in cls];batch=[];seen=set();mu=np.asarray(source['vertex']['mu']);rng=np.random.default_rng(100+a.index)
 warm=[source]+([pickle.load(open(S/'state'/a.warm_state,'rb'))] if a.warm_state else []);warm_placements=[]
 for st0 in warm:
  mu0=np.asarray(st0['vertex']['mu'])
  for r,pl in enumerate(st0['placements']):
   if (r<len(mu0) and mu0[r]>1e-6*max(1,float(mu0.max(initial=0)))) or rng.random()<.1:warm_placements.append(pl)
 for _,p0,_ in warm_placements:
  for point in tbnb.rot_points(p0):
   for ci,c in enumerate(cls):
    if tbnb.contains(c,fbo[ci],point):
     b,th=tbnb._b_of(fcs[ci],point[2])
     if b is not None:
      key=(ci,*[round(float(v),12) for v in (*point[:2],th)])
      if key not in seen:seen.add(key);batch.append((ci,(*point[:2],th),b))
 for ci,fc in enumerate(fcs):
  for _ in range(40):
   iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];bx=fc['box'];x0,x1=max(r,bx[0]),min(tbnb.LF-r,bx[1]);y0,y1=max(r,bx[2]),min(tbnb.LF-r,bx[3])
   if x0<=x1 and y0<=y1:batch.append((ci,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
 add(batch);K,C=lp.K,lp.C;eta=K+C;lp.h.addVar(-highspy.kHighsInf,highspy.kHighsInf)
 lp.h.changeColsCost(K+C+1,np.arange(K+C+1,dtype=np.int32),np.array([0.]*(K+C)+[-1.]))
 def row(v,with_eta,lower):
  vals=np.concatenate([-system.cost,np.asarray(v,dtype=float),[-1.] if with_eta else [0.]]);nz=np.flatnonzero(vals).astype(np.int32);lp.h.addRow(lower,highspy.kHighsInf,len(nz),nz,vals[nz])
 row(counts,False,1e-4)
 if not a.support:
  for v in neighbors:row(v,True,0.)
 else:
  # Exact support function: each occupied source band contributes n identical loss candidates.
  moving=[g for g in groups if len(g)>1];tau=K+C+1;lp.h.addVar(0.,highspy.kHighsInf);pen=[]
  for g in moving:
   for j in g:
    if not classes[j]['n']:continue
    z=lp.h.getNumCol();lp.h.addVar(0.,highspy.kHighsInf);pen.append((z,classes[j]['n']))
    for other in g:
     if other==j:continue
     lp.h.addRow(0.,highspy.kHighsInf,4,np.array([tau,z,K+inverse[j],K+inverse[other]],dtype=np.int32),np.array([1.,1.,-1.,1.]))
  # sum(seed gamma)-cost-r*tau-sum(n*h)-eta >= 0
  vals=np.r_[-system.cost,counts.astype(float),-1.,-float(a.radius),[-float(n) for _,n in pen]];nz=np.flatnonzero(vals).astype(np.int32);assert len(vals)==lp.h.getNumCol();lp.h.addRow(0.,highspy.kHighsInf,len(nz),nz,vals[nz])
 it=0;status='budget';phase=4
 while time.time()-wall<a.budget and it<250:
  lp._dirty=True;obj=lp.solve();it+=1
  if lp.status!='Optimal':status=lp.status;break
  W={o:float(w) for o,w in enumerate(lp.w) if w>0};Gs=lp.G[:C]
  outs=capped_lp._grouped_sweeps(lp,[(fc['box'],fc['ivs'][::phase],1. if ci==0 else Gs[ci],3) for ci,fc in enumerate(fcs)],W)
  batch=[]
  for ci,vs in enumerate(outs):
   target=1. if ci==0 else Gs[ci]
   for iv,values in zip(fcs[ci]['ivs'][::phase],vs):
    for value,point in values:
     if value<target-1e-7:batch.append((ci,point,iv['b']))
  if it==1 or it%5==0:print('ITER '+json.dumps(dict(it=it,eta=-obj,viol=len(batch),rows=lp.h.getNumRow(),phase=phase,cpu=time.process_time()-cpu)),flush=True)
  if batch:add(batch)
  elif phase==4:phase=1
  else:status='converged';break
 W={o:float(w) for o,w in enumerate(lp.w) if w>0};gam=tbnb.class_mins_tied_grouped(fcs,W,1,type('SW',(),dict(S=system,L=tbnb.LF))());cost=float(system.cost@lp.w)
 seed_margin=float(counts@np.array(gam)-cost);neighbor_margin=float(min(v@np.array(gam)-cost for v in neighbors));sol=lp.h.getSolution();dual=np.asarray(sol.row_dual)
 state=dict(meta=dict(source['meta'],id=f'AP{a.index}_{a.label}',fam=fam),classes=cls,order=list(range(C)),width=source['width'],placements=lp.placements,vertex=dict(w=lp.w.copy(),G=np.asarray(gam),mu=np.array([abs(dual[r]) for r in placement_rows]),M=cost,lam=0,status=lp.status),cg_orbits=pts,new_points=[],rules=rules,nbase=source['nbase'],hist=[])
 path=S/'state'/f'{fam}_AP{a.index}_{a.label}.pkl';pickle.dump(state,open(path,'wb'))
 report=dict(evidence='NUMERISCH',index=a.index,node=p['node'],status=status,iterations=it,radius=a.radius,support_function=a.support,centroid=a.centroid,band6=a.band6,uniform8=a.uniform8,edges=edges,neighbors=len(neighbors),seed_margin=seed_margin,neighbor_margin=neighbor_margin,state=str(path),cpu=time.process_time()-cpu,wall=time.time()-wall)
 (S/'data'/f'robust_{a.index}_{a.label}.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps(report),flush=True)
if __name__=='__main__':main()
