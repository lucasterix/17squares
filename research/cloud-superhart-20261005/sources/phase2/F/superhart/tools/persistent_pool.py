"""NUMERISCH: Profil-Pricing mit gemeinsamem Platzierungs-LP und warmer Basis.

Die Normierung folgt wie node_init der größten Nicht-Eckklasse. Bei einem
Profilwechsel ändern sich nur Gamma-Schranken und Zielfunktion. Ausschluss
entscheidet allein der vollständige Minimatest, niemals die LP-Zielfunktion.
"""
import argparse,json,math,os,pickle,sys,time
from pathlib import Path
import numpy as np,highspy
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--rounds',type=int,default=100);ap.add_argument('--budget',type=float,default=5400);ap.add_argument('--profile_budget',type=float,default=600);ap.add_argument('--label',default='persist');ap.add_argument('--active-only',action='store_true');ap.add_argument('--warm-state');a=ap.parse_args()
 wall=time.time();cpu=time.process_time();pilot=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index]
 fam=pilot['fam'];parent=pilot['classes'];srcpath=S/'state'/Path(pilot['states']['final_state']).name;source=pickle.load(open(srcpath,'rb'))
 import tbnb,sysbuild,capped_lp
 from tied_lp import TiedCappedLP
 tbnb.init_worker(str(S/'data'/('tbnb_'+fam)));edges=[0,620,1057,1495,1949,2243,2486];classes=[];groups=[]
 for c in parent:
  es=[c['k0'],c['k1']] if c['name'].startswith('corner') else sorted(set([c['k0'],c['k1']]+[e for e in edges if c['k0']<e<c['k1']]))
  g=[]
  for b,(lo,hi) in enumerate(zip(es,es[1:])):g.append(len(classes));classes.append(dict(c,n=0,k0=lo,k1=hi,name=c['name']+'.b'+str(b)))
  groups.append(g)
 fcs=[tbnb.fclass(c,source['width']) for c in classes];pts=list(source['cg_orbits'])+list(source.get('new_points',[]));rules=list(source.get('rules',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules)
 lp=TiedCappedLP(system,tbnb.LF,fcs,cap=120,wmax=2);K,C=lp.K,lp.C
 # Zu Beginn ist keine Klasse normiert; jedes spätere Profil wählt selbst.
 lp.h.changeColsBounds(C,np.arange(K,K+C,dtype=np.int32),np.full(C,-highspy.kHighsInf),np.full(C,highspy.kHighsInf))
 fbo=[tbnb.fbox(c) for c in classes];seen=set();batch=[];rng=np.random.default_rng(9100+a.index)
 def warm_state(st):
  mu=np.asarray(st['vertex']['mu']);cutoff=1e-6*max(1,float(mu.max(initial=0)))
  for r,(_,p0,_) in enumerate(st['placements']):
   if not (r<len(mu) and mu[r]>cutoff):continue
   for point in tbnb.rot_points(p0):
    for ci,c in enumerate(classes):
     if tbnb.contains(c,fbo[ci],point):
      b,th=tbnb._b_of(fcs[ci],point[2])
      key=(ci,*[round(float(v),11) for v in (*point[:2],th)])
      if b is not None and key not in seen:seen.add(key);batch.append((ci,(*point[:2],th),b))
 warm_state(source)
 if a.warm_state:
  old=pickle.load(open(S/'state'/a.warm_state,'rb'));assert old['cg_orbits']==pts and old['rules']==rules;warm_state(old)
 for ci,fc in enumerate(fcs):
  for _ in range(60):
   iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];bx=fc['box'];x0,x1=max(r,bx[0]),min(tbnb.LF-r,bx[1]);y0,y1=max(r,bx[2]),min(tbnb.LF-r,bx[3])
   if x0<=x1 and y0<=y1:batch.append((ci,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
 lp.add_rows(batch);pool=[];known=set();events=[]
 def add_weight(path,w=None,gam=None):
  path=Path(path)
  if str(path) in known:return
  before=time.process_time()
  if w is None:
   st=pickle.load(open(path,'rb'));sy,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st.get('rules',[]));w=np.asarray(st['vertex']['w']);cost=float(sy.cost@w)
   gam=tbnb.class_mins_tied_grouped(fcs,{i:float(v) for i,v in enumerate(w) if v>0},1,type('SW',(),dict(S=sy,L=tbnb.LF))())
  else:cost=float(system.cost@w)
  rec=dict(state=str(path),cost=cost,gamma=np.asarray(gam).tolist(),cpu=time.process_time()-before);pool.append(rec);known.add(str(path));print('WEIGHT '+json.dumps({k:v for k,v in rec.items() if k!='gamma'}),flush=True)
 def import_finished():
  p=S/'data'/f'adaptive_{a.index}.json'
  if not p.exists():return
  d=json.loads(p.read_text());assert d['classes']==[dict(c,n=1) for c in classes]
  for rec in d['pool']:
   if rec['state'] not in known:pool.append(rec);known.add(rec['state'])
 def save(status):
  d=dict(evidence='NUMERISCH',index=a.index,node=pilot['node'],status=status,classes=classes,groups=groups,parent_counts=[c['n'] for c in parent],V=math.prod(math.comb(c['n']+len(g)-1,len(g)-1) for c,g in zip(parent,groups)),pool=pool,events=events,cpu=time.process_time()-cpu,wall=time.time()-wall,rows=lp.h.getNumRow())
  path=S/'data'/f'persistent_{a.index}_{a.label}.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2));tmp.replace(path)
 import_finished()
 if not pool:
  add_weight(srcpath);add_weight(S/'state'/('f9_c4_F1prof_I0.pkl' if fam=='f9_c4' else 'f10_c3_Bprof_I0.pkl'));add_weight(S/'state'/f'{fam}_A{a.index}hard_I0.pkl')
 for it in range(a.rounds):
  if time.time()-wall>a.budget:save('total_budget');return
  import_finished();h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('time_limit',30.);h.setOptionValue('mip_rel_gap',0.)
  ub=np.array([float(next(c['n'] for c,g in zip(parent,groups) if j in g)) for j in range(C)]+[1.]);h.addVars(C+1,np.zeros(C+1),ub);h.changeColsIntegrality(C,np.arange(C,dtype=np.int32),np.array([highspy.HighsVarType.kInteger]*C));h.changeColCost(C,-1.)
  for c,g in zip(parent,groups):h.addRow(c['n'],c['n'],len(g),np.array(g,dtype=np.int32),np.ones(len(g)))
  for rec in pool:h.addRow(-highspy.kHighsInf,1.+1e-5,C+1,np.arange(C+1,dtype=np.int32),np.r_[np.array(rec['gamma'])/rec['cost'],1.])
  h.run();ms=h.getModelStatus();event=dict(iteration=it,mip_status=h.modelStatusToString(ms))
  if ms==highspy.HighsModelStatus.kInfeasible:events.append(event);save('numeric_mip_cover_requires_exact_replay');return
  if not h.getSolution().value_valid:events.append(event);save('pricing_unknown');return
  counts=np.rint(np.asarray(h.getSolution().col_value)[:C]).astype(int);assert all(sum(counts[g])==c['n'] for c,g in zip(parent,groups));event['counts']=counts.tolist();event['pool_best_margin']=max(float(np.array(rec['gamma'])@counts/rec['cost']-1) for rec in pool);assert event['pool_best_margin']<=1.2e-5
  ref=min((j for j,c in enumerate(classes) if not c['name'].startswith('corner') and counts[j]),key=lambda j:(-counts[j],j))
  lo=np.full(C,-highspy.kHighsInf);hi=np.full(C,highspy.kHighsInf)
  if a.active_only:lo[counts==0]=hi[counts==0]=0.
  lo[ref]=hi[ref]=1.;lp.h.changeColsBounds(C,np.arange(K,K+C,dtype=np.int32),lo,hi);lp.h.changeColsCost(C,np.arange(K,K+C,dtype=np.int32),-counts.astype(float))
  for j,n in enumerate(counts):lp.classes[j]['n']=int(n)
  lp.set_margin(0);lp._dirty=True;start=time.time();startcpu=time.process_time();phase=16;hist=[];status='budget';mins=None;gap=None
  active=[j for j,n in enumerate(counts) if n] if a.active_only else list(range(C))
  def true_check():
   if not a.active_only:return lp.true_check()
   original=lp.classes;lp.classes=[original[j] for j in active]
   try:ok,sp,gm=lp.true_check()
   finally:lp.classes=original
   return ok,sp,gm
  def active_margin(eps):
   lp.margin=float(eps);lp._dirty=True;lower=np.array([eps if counts[ci]>0 else 0. for ci,_,_ in lp.placements]);lp.h.changeRowsBounds(len(lower),np.arange(1,1+len(lower),dtype=np.int32),lower,np.full(len(lower),highspy.kHighsInf))
  for k in range(250):
   if time.time()-start>a.profile_budget or time.time()-wall>a.budget:break
   obj=lp.solve()
   if lp.status!='Optimal':status=lp.status;break
   if k%5==0 and obj<-.005:
    ok,gap,mins=true_check()
    if ok:status='excluded';break
   W={o:float(w) for o,w in enumerate(lp.w) if w>0};Gs=lp.G
   outs=capped_lp._grouped_sweeps(lp,[(fcs[ci]['box'],fcs[ci]['ivs'][::phase],float(Gs[ci]),3) for ci in active],W);batch=[]
   for ci,vs in zip(active,outs):
    for iv,values in zip(fcs[ci]['ivs'][::phase],vs):
     for value,point in values:
      if value<Gs[ci]-1e-7:batch.append((ci,point,iv['b']))
   if k%10==0:print('ITER '+json.dumps(dict(profile=it,it=k,obj=obj,viol=len(batch),rows=lp.h.getNumRow(),phase=phase,cpu=time.process_time()-startcpu)),flush=True)
   if batch:lp.add_rows(batch)
   elif phase>1:phase=4 if phase==16 else 1
   else:
    ok,gap,mins=true_check()
    if ok:status='excluded';break
    if lp.binding():lp.relax();continue
    if obj<-.002 and lp.margin==0:
     if a.active_only:active_margin(.001)
     else:lp.set_margin(.001)
     continue
    status='not_excluded';break
  if status=='excluded':
   assert mins is not None and sum(counts[j]*m for j,m in zip(active,mins))>float(system.cost@lp.w)*(1+1e-5)
   if a.active_only:
    gm=np.zeros(C);gm[active]=mins;inactive=[j for j in range(C) if not counts[j]];gm[inactive]=tbnb.class_mins_tied_grouped([fcs[j] for j in inactive],{o:float(w) for o,w in enumerate(lp.w) if w>0},1,type('SW',(),dict(S=system,L=tbnb.LF))());mins=gm
  else:
   mins=tbnb.class_mins_tied_grouped(fcs,{o:float(w) for o,w in enumerate(lp.w) if w>0},1,type('SW',(),dict(S=system,L=tbnb.LF))())
   gap=sum(n*m for n,m in zip(counts,mins))/float(system.cost@lp.w)-1
   if gap>1e-5:status='excluded'
  path=S/'state'/f'{fam}_A{a.index}{a.label}{it}.pkl';st=dict(meta=dict(source['meta'],id=f'A{a.index}{a.label}{it}',fam=fam),classes=[dict(c,n=int(n)) for c,n in zip(classes,counts)],order=list(range(C)),width=source['width'],placements=lp.placements,vertex=dict(w=lp.w.copy(),G=np.asarray(mins),mu=lp.mu.copy(),M=float(system.cost@lp.w),lam=0,status=lp.status),cg_orbits=pts,new_points=[],rules=rules,nbase=source['nbase'],hist=[])
  pickle.dump(st,open(path,'wb'));event.update(status=status,state=str(path),gap_relative=gap,iterations=k+1,cpu=time.process_time()-startcpu,wall=time.time()-start,rows=lp.h.getNumRow(),reference=ref);events.append(event);add_weight(path,lp.w,mins);save('running');print('PROFILE '+json.dumps(event),flush=True)
  if status!='excluded':save('unclosed_profile');return
 save('round_budget')
if __name__=='__main__':main()
