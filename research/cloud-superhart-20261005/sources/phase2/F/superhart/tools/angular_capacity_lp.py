"""NUMERISCH: zwei BEWIESENE neigungsabhängige Zählregeln als Dual-Ladungen.

Keine neue Regel-Bahn. Zusätzliche globale Ladung alpha(theta,class) hat
Budget b. Für jedes Elternteil ist Gamma=min_b(gamma_b+lambda*alpha_b).
"""
import argparse,json,os,pickle,sys,time
from pathlib import Path
import numpy as np,highspy
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--budget',type=float,default=1800);a=ap.parse_args();wall=time.time();cpu=time.process_time();p=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index];fam=p['fam'];parent=p['classes'];source=pickle.load(open(S/'state'/Path(p['states']['final_state']).name,'rb'))
 import tbnb,sysbuild,capped_lp
 from tied_lp import TiedCappedLP
 tbnb.init_worker(str(S/'data'/('tbnb_'+fam)));order=sorted(range(len(parent)),key=lambda j:(parent[j]['name'].startswith('corner'),-parent[j]['n']));parent=[parent[j] for j in order];classes=[];groups=[];alpha=[]
 assert all(c['k0']==0 and c['k1']==2486 for c in parent),'Dieser Pilot setzt volle Eltern-Winkelketten voraus'
 frame=sum(c['n'] for c in parent if not c['name'].startswith('int'));q=sum(c['n']*(2 if c['name'].startswith('corner') else 1) for c in parent if not c['name'].startswith('int'));bounds=np.array([min(q,12,24-q),frame-2 if q>12 else frame],dtype=float)
 for c in parent:
  es=sorted(set([c['k0'],c['k1']]+[1949] if c['k0']<1949<c['k1'] else [c['k0'],c['k1']]));g=[]
  for b,(lo,hi) in enumerate(zip(es,es[1:])):
   g.append(len(classes));classes.append(dict(c,n=c['n'] if b==0 else 0,k0=lo,k1=hi,name=c['name']+'.z'+str(b)));high=int(lo>=1949 and not c['name'].startswith('int'));alpha.append([high*(2 if c['name'].startswith('corner') else 1),high])
  groups.append(g)
 alpha=np.array(alpha,dtype=float);fcs=[tbnb.fclass(c,source['width']) for c in classes];pts=list(source['cg_orbits'])+list(source.get('new_points',[]));rules=list(source.get('rules',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules);lp=TiedCappedLP(system,tbnb.LF,fcs,cap=120,wmax=2);K,C=lp.K,lp.C
 lp.h.addVars(2,np.zeros(2),np.full(2,highspy.kHighsInf));lp.h.changeColsCost(2,np.arange(K+C,K+C+2,dtype=np.int32),bounds)
 for g in groups:
  for ci in g[1:]:
   vals=np.r_[1.,-1.,alpha[ci]-alpha[g[0]]];idx=np.array([K+ci,K+g[0],K+C,K+C+1],dtype=np.int32);lp.h.addRow(0.,0.,4,idx,vals)
 # Normierte Referenzklasse ist wie beim Eltern-LP die größte Nicht-Eckklasse.
 placement_rows=[];seen=set();fbo=[tbnb.fbox(c) for c in classes];batch=[];mu=np.asarray(source['vertex']['mu']);rng=np.random.default_rng(2100+a.index)
 def add(items):
  if not items:return
  first=lp.h.getNumRow();placement_rows.extend(range(first,first+len(items)));lp.add_rows(items)
 for r,(_,point,_) in enumerate(source['placements']):
  if r>=len(mu) or mu[r]<=1e-6*max(1,float(mu.max(initial=0))):continue
  for p0 in tbnb.rot_points(point):
   for ci,c in enumerate(classes):
    if tbnb.contains(c,fbo[ci],p0):
     b,th=tbnb._b_of(fcs[ci],p0[2]);key=(ci,*[round(float(v),11) for v in (*p0[:2],th)])
     if b is not None and key not in seen:seen.add(key);batch.append((ci,(*p0[:2],th),b))
 for ci,fc in enumerate(fcs):
  for _ in range(80):
   iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];bx=fc['box'];x0,x1=max(r,bx[0]),min(tbnb.LF-r,bx[1]);y0,y1=max(r,bx[2]),min(tbnb.LF-r,bx[3])
   if x0<=x1 and y0<=y1:batch.append((ci,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
 add(batch);phase=16;status='budget';hist=[];gam=None
 def fullcheck():
  W={o:float(w) for o,w in enumerate(lp.w) if w>0};gm=np.array(tbnb.class_mins_tied_grouped(fcs,W,1,type('SW',(),dict(S=system,L=tbnb.LF))()));lam=np.maximum(np.array(lp.h.getSolution().col_value)[K+C:K+C+2],0);G=[min(gm[j]+float(alpha[j]@lam) for j in g) for g in groups];cost=float(system.cost@lp.w)+float(bounds@lam);charge=sum(c['n']*v for c,v in zip(parent,G));return gm,lam,G,cost,charge
 for it in range(300):
  if time.time()-wall>a.budget:break
  obj=lp.solve();lam=np.maximum(np.array(lp.h.getSolution().col_value)[K+C:K+C+2],0);G=lp.G[:C]
  if lp.status!='Optimal':status=lp.status;break
  if it%10==0 and obj<parent[0]['n']-.02:
   gam,lam,pg,cost,charge=fullcheck()
   if charge>cost*(1+1e-5):status='excluded_angular_capacity';break
  W={o:float(w) for o,w in enumerate(lp.w) if w>0};outs=capped_lp._grouped_sweeps(lp,[(fc['box'],fc['ivs'][::phase],float(G[ci]),3) for ci,fc in enumerate(fcs)],W);batch=[]
  for ci,vs in enumerate(outs):
   for iv,values in zip(fcs[ci]['ivs'][::phase],vs):
    for value,point in values:
     if value<G[ci]-1e-7:batch.append((ci,point,iv['b']))
  if it%10==0:print('ITER '+json.dumps(dict(it=it,obj=obj,gap=obj-parent[0]['n'],lam=lam.tolist(),viol=len(batch),rows=lp.h.getNumRow(),phase=phase,cpu=time.process_time()-cpu)),flush=True)
  hist.append(dict(it=it,obj=obj,lam=lam.tolist(),phase=phase,viol=len(batch)))
  if batch:add(batch)
  elif phase>1:phase=4 if phase==16 else 1
  else:status='converged';break
 gam,lam,pg,cost,charge=fullcheck();gap=cost-charge
 if gap< -1e-5*cost:status='excluded_angular_capacity'
 dual=np.asarray(lp.h.getSolution().row_dual);path=S/'state'/f'{fam}_B{a.index}angular.pkl';st=dict(meta=dict(source['meta'],id=f'B{a.index}angular',fam=fam),classes=classes,order=list(range(C)),width=source['width'],placements=lp.placements,vertex=dict(w=lp.w.copy(),G=gam,mu=np.array([abs(dual[r]) for r in placement_rows]),M=float(system.cost@lp.w),lam=0,status=lp.status),cg_orbits=pts,new_points=[],rules=rules,nbase=source['nbase'],hist=hist,angular_capacity=dict(parent=parent,groups=groups,alpha=alpha.tolist(),bounds=bounds.tolist(),multipliers=lam.tolist()))
 pickle.dump(st,open(path,'wb'));d=dict(evidence='NUMERISCH',index=a.index,node=p['node'],status=status,parent_classes=parent,groups=groups,band_classes=classes,alpha=alpha.tolist(),bounds=bounds.tolist(),multipliers=lam.tolist(),parent_gamma=pg,raw_gamma=gam.tolist(),charge=charge,budget=cost,gap=gap,iterations=it+1,rows=lp.h.getNumRow(),state=str(path),cpu=time.process_time()-cpu,wall=time.time()-wall);(S/'data'/f'angular_{a.index}.json').write_text(json.dumps(d,indent=2));print('RESULT '+json.dumps(d),flush=True)
if __name__=='__main__':main()
