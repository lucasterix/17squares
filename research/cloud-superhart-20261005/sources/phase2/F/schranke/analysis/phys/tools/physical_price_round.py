"""NUMERISCHER bildweiser LP-Pilot mit positiv bepreister Spaltenauswahl."""
import argparse,json,os,pickle,sys,time,hashlib
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from physical_frame_lp import PhysicalLP

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('price');ap.add_argument('--tag',required=True);ap.add_argument('--new',type=int,default=40);ap.add_argument('--maxit',type=int,default=45);ap.add_argument('--budget',type=float,default=900);ap.add_argument('--min-cost',action='store_true');a=ap.parse_args();start=time.process_time();sp=Path(a.state);st=pickle.load(open(sp,'rb'));priced=json.loads(Path(a.price).read_text());assert priced['state_sha256']==hashlib.sha256(sp.read_bytes()).hexdigest();original=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));pts=list(original['cg_orbits'])+list(original.get('new_points',[]));base,_,_=sysbuild.build_system(tbnb.G['S'],pts,original['rules']);parents=list(map(tuple,st['parents']));candidates=[tuple(x['parent']) for x in priced['candidates']];candidates=[x for x in candidates if x not in parents]
    def orbit(parent):
        oi,j=parent;ob=base.orbits[oi];return ob if j==-1 else dict(ob,images=[ob['images'][j]])
    # Auswahl nur einmal je Triggervektor auf dem aktuellen positiven Support.
    small=OrbitSystem(base.xy,[orbit(x) for x in candidates]);mu=np.asarray(st['vertex']['mu']);positive=[p for m,p in zip(mu,st['placements']) if m>1e-8];pattern=np.zeros((len(candidates),len(positive)),bool)
    for k,(_,pb,b) in enumerate(positive):
        ids,vs=small.row_sparse(pb,b);pattern[ids,k]=True
    selected=[];seen=set()
    for i,parent in enumerate(candidates):
        sig=np.packbits(pattern[i]).tobytes()
        if sig in seen:continue
        seen.add(sig);selected.append(parent)
        if len(selected)>=a.new:break
    parents+=selected;system=OrbitSystem(base.xy,[orbit(x) for x in parents]);xy=base.xy.copy();xy[:,0]=tbnb.LF-xy[:,0];mirrored=OrbitSystem(xy,system.orbits);classes=st['classes'];ivs=st['sourceclasses'][0]['ivs']
    if a.min_cost:
        from physical_cost_lp import CostPhysicalLP
        cls=CostPhysicalLP
    else:cls=PhysicalLP
    lp=cls(system,mirrored,tbnb.LF,classes,ivs);lp.relax(factor=max(2.,1.01*float(st['report'].get('wmax',2.))/lp.wmax,1.01*float(st['report'].get('cap',120.))/lp.cap));lp.h.setOptionValue('presolve','choose');lp.add_rows(st['placements']);seed=np.r_[st['vertex']['w'],np.zeros(len(selected))]*(1+1e-6)
    assert float(seed.max())<lp.wmax and float(system.cost@seed)<lp.cap;idx=np.arange(lp.K,dtype=np.int32);lp.h.changeColsBounds(lp.K,idx,seed,seed);lp._dirty=True;v=lp.solve();assert lp.status=='Optimal';print('SEED '+json.dumps(dict(M=v,columns=lp.K,added=len(selected),rows=lp.nrows,cpu=time.process_time()-start)),flush=True);lp.h.changeColsBounds(lp.K,idx,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.h.setOptionValue('presolve','off');capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=True;os.environ['EARLY_OPEN']=os.environ.get('PHYS_EARLY_OPEN','0.001');os.environ['EARLY_OPEN_IT']='3'
    if a.min_cost:lp.lex_enabled=True
    try:status,M,info=capped_lp.run_capped(lp,classes[0]['n'],maxit=a.maxit,strides=(16,4,1),eps_split=None,t_budget=a.budget,verbose=True,every=1,cap_rows=1800,stall_it=7,purge_min=100000000)
    except capped_lp.LPTimeout as exc:status='LP_TIMEOUT';M=None;info={'error':str(exc)}
    W={i:float(w) for i,w in enumerate(lp.w) if w>0};cost=float(system.cost@lp.w);gammas=[lp._class_min(cl,W,1) for cl in classes];surplus=float(sum(cl['n']*g for cl,g in zip(classes,gammas))-cost);sol=lp.h.getSolution();lam=abs(float(sol.row_dual[0]));at=np.nonzero(lp.w>=lp.wmax*(1-1e-3))[0];bd=float(np.abs(np.asarray(sol.col_dual)[at]).max()) if len(at) else 0.
    if a.min_cost:lam=lp.primary_cap_dual;bd=lp.primary_bound_dual
    out=dict(type='physical_priced_image_lp_v1',evidence='NUMERISCH',state=a.state,price=a.price,source=st['source'],source_M=float(st['vertex']['M']),M=float(M) if M is not None else None,need=classes[0]['n'],sampled_lower_gap=float(M-classes[0]['n']) if M is not None else None,status=status,min_cost=a.min_cost,dual_is_primary=True,added_images=[list(x) for x in selected],columns=lp.K,rows=lp.nrows,cost=cost,cap_dual=lam,max_active_weight_bound_dual=bd,true_minima=list(map(float,gammas)),true_surplus=surplus,physical_case_numerically_excluded=bool(surplus>cost*1e-5),whole_test_node_closed=False,cpu=time.process_time()-start,info=info)
    assert all(c.isalnum() or c in '_-' for c in a.tag);report=dict(st['report'],cap_dual=lam,cap=lp.cap,wmax=lp.wmax,max_active_weight_bound_dual=bd)
    save=dict(st,report=report,parents=[list(x) for x in parents],placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M),priced_report=out);pickle.dump(save,open(Path('state',a.tag+'.pkl'),'wb'));Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
