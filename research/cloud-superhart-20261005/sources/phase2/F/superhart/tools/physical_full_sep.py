"""NUMERISCH: ganze physische Winkelketten, zweite Kostenoptimierung."""
import os,sys,json,pickle,time,argparse
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,highspy,tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from physical_frame_lp import PhysicalLP,T
from wall_point_lp import WallPointLP

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);ap.add_argument('--maxit',type=int,default=12);ap.add_argument('--budget',type=float,default=2400);a=ap.parse_args();start=time.process_time();wallstart=time.monotonic();st=pickle.load(open(a.state,'rb'));src=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+src['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],list(src['cg_orbits'])+list(src.get('new_points',[])),src['rules']);orbits=[]
    for oi,j in st['parents']:
        if oi<0:continue
        ob=base.orbits[oi].copy()
        if j>=0:ob['images']=[ob['images'][j]]
        orbits.append(ob)
    system=OrbitSystem(base.xy,orbits);xy=base.xy.copy();xy[:,0]=float(T)-xy[:,0];mirrored=OrbitSystem(xy,orbits);classes=st['classes'];points=st['report'].get('wall_points');lp=WallPointLP(system,mirrored,float(T),classes,classes[0]['ivs'],json.loads(Path(points).read_text())['points']) if points else PhysicalLP(system,mirrored,float(T),classes,classes[0]['ivs']);lp.relax(st['report'].get('cap',120)/lp.cap)
    original_cap=lp.cap;lp.cap=40.;lp.h.changeRowBounds(0,-highspy.kHighsInf,lp.cap)
    primary=np.r_[lp.S.cost,[0.]+[-cl['n'] for cl in classes[1:]]];nz=np.nonzero(primary)[0].astype(np.int32);secondary_row=lp.h.getNumRow();lp.h.addRow(-highspy.kHighsInf,highspy.kHighsInf,len(nz),nz,primary[nz]);lp.off=2;lp.add_rows(st['placements']);lp.h.setOptionValue('presolve','choose');gids=np.arange(lp.K,lp.K+len(classes),dtype=np.int32);gprimary=primary[lp.K:];need=classes[0]['n'];history=[];status='budget';M=None
    w=np.asarray(st['vertex']['w']);minimum=float('inf')
    for ci,p,b in st['placements']:
        if ci:continue
        nz,v=lp.S.base.row_sparse(p,b) if points else lp.S.row_sparse(p,b);value=float(w[nz]@v)
        if points:value+=sum(w[j]*x for j,x in lp.values(ci,p))
        minimum=min(minimum,value)
    assert minimum>0;seed=w*(1+1e-5)/minimum;assert lp.S.cost@seed<lp.cap and seed.max()<lp.wmax
    ids=np.arange(lp.K,dtype=np.int32);lp.h.changeColsBounds(lp.K,ids,seed,seed);lp._dirty=True;lp.solve();assert lp.status=='Optimal';lp.h.changeColsBounds(lp.K,ids,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.h.setOptionValue('presolve','off')
    print('SETUP '+json.dumps(dict(columns=lp.K,rows=lp.nrows,need=need,full_chain_intervals=[len(cl['ivs']) for cl in classes])),flush=True)
    for it in range(a.maxit):
        chosen_solver=os.environ.get('PHYSICAL_FULL_SOLVER','ipm');lp.h.setOptionValue('solver',chosen_solver)
        lp.h.changeRowBounds(secondary_row,-highspy.kHighsInf,highspy.kHighsInf);lp.h.changeColsCost(len(classes),gids,gprimary);lp._dirty=True
        try:M=lp.solve()
        except capped_lp.LPTimeout as exc:
            status='LP_TIMEOUT';history.append(dict(it=it,stage='primary',error=str(exc),cpu=time.process_time()-start));break
        bind=lp.binding()
        if M>=need+.001 and bind and lp.cap<original_cap:
            lp.cap=min(original_cap,3*lp.cap);lp.h.changeRowBounds(0,-highspy.kHighsInf,lp.cap);lp._dirty=True;M=lp.solve();bind=lp.binding()
        if M>=need+.001 and not bind:status='not_excluded';history.append(dict(it=it,primary_value=float(M),binding=bind,early_positive_lower_bound=True,cpu=time.process_time()-start));break
        target=M+.002;lp.h.changeRowBounds(secondary_row,-highspy.kHighsInf,target);lp.h.changeColsCost(len(classes),gids,np.zeros(len(classes)));lp._dirty=True
        try:cost=lp.solve()
        except capped_lp.LPTimeout as exc:
            status='LP_TIMEOUT';history.append(dict(it=it,stage='secondary',error=str(exc),cpu=time.process_time()-start));break
        secondary=float(primary@np.r_[lp.w,lp.G]);assert secondary<=target+1e-5
        ok,surplus,mins=lp.true_check();r=dict(it=it,primary_value=float(M),secondary_primary_value=secondary,minimum_cost=float(cost),check_relative_surplus_bound=float(surplus),full_minimum_check_pass=bool(ok),cpu=time.process_time()-start);print('CHECK '+json.dumps(r),flush=True)
        if ok:status='excluded';history.append(r);break
        W={i:float(w) for i,w in enumerate(lp.w) if w>0};batch=[]
        for ci,cl in enumerate(classes):
            target_g=lp.G[ci]
            for box in cl['boxes']:
                for mirror in cl.get('mirrors',(False,True)):
                    for iv in cl['ivs']:
                        for v,p in lp.sweep(iv,box,mirror,W,target_g-1e-7,2):
                            if v<target_g-1e-7:batch.append((ci,p,iv['b']))
        lp.add_rows(batch);r.update(full_separation_rows_added=len(batch),rows=lp.nrows);history.append(r);print('SEPARATED '+json.dumps(r),flush=True)
        if not batch:status='full_separation_without_exclusion';break
        if time.monotonic()-wallstart>a.budget:break
    out=dict(type='physical_full_chain_min_cost_lp_v1',evidence='NUMERISCH',source=a.state,counts=st['report']['counts'],solver=os.environ.get('PHYSICAL_FULL_SOLVER','ipm'),status=status,primary_value=float(M) if M is not None else None,need=need,history=history,columns=lp.K,rows=lp.nrows,cpu=time.process_time()-start,numerically_excluded_profile=status=='excluded',whole_test_node_closed=False,verified_exact=False);saved=dict(st);saved['vertex']=dict(w=lp.w,G=lp.G,M=float(M) if M is not None else None,mu=None,dual_type='secondary_not_for_primary_pricing');saved['full_sep_report']=out;pickle.dump(saved,open(S/'state'/(a.tag+'.pkl'),'wb'));(S/'data'/(a.tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
