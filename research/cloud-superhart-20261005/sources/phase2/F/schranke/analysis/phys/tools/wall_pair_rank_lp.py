"""NUMERISCH: vollständige Winkel-Separation in einem physischen Rangfall."""
import argparse,json,os,pickle,sys,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from wall_pair_rank_probe import RankPhysicalLP,rank_classes,qlower
from physical_cost_lp import CostPhysicalLP
class RankCostLP(CostPhysicalLP,RankPhysicalLP):pass
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=1800);ap.add_argument('--maxit',type=int,default=25);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));original=pickle.load(open(st['source'],'rb'));assert sum(c['n'] for c in original['classes'] if c['name']=='corner')==4;tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],list(original['cg_orbits'])+list(original.get('new_points',[])),original['rules']);orbits=[]
    for oi,j in st['parents']:
        ob=base.orbits[oi];orbits.append(ob if j==-1 else dict(ob,images=[ob['images'][j]]))
    system=OrbitSystem(base.xy,orbits);xy=base.xy.copy();xy[:,0]=tbnb.LF-xy[:,0];mirrored=OrbitSystem(xy,orbits);classes,sc=rank_classes(st);lp=RankCostLP(system,mirrored,tbnb.LF,classes,sc[0]['ivs']);lp.relax(factor=max(2.,1.01*float(st['report']['wmax'])/lp.wmax,1.01*float(st['report']['cap'])/lp.cap));batch=[]
    mapping={cl['name']:i for i,cl in enumerate(classes)}
    for ci,p,b in st['placements']:
        oldname=st['classes'][ci]['name'];targets=[mapping[oldname]] if oldname in mapping else [mapping[oldname+'.lo'],mapping[oldname+'.hi']]
        for j in targets:
            cl=classes[j];iv=min(cl['ivs'],key=lambda z:abs(z['theta']-abs(p[2])))
            for box in cl['boxes']:
                if bool(box[4])!=bool(p[2]<0):continue
                bb=list(box[:4])
                if len(box)>6:
                    rank,axis=box[6:8];qq=float(qlower(iv))+.48
                    if rank==0:bb[2*axis+1]-=qq
                    else:bb[2*axis]+=qq
                if bb[0]-1e-12<=p[0]<=bb[1]+1e-12 and bb[2]-1e-12<=p[1]<=bb[3]+1e-12:batch.append((j,p,b));break
    lp.h.setOptionValue('presolve','choose');lp.add_rows(batch);seed=np.asarray(st['vertex']['w']);normal=min(float(system.row(p,b)@seed) for ci,p,b in batch if ci==0);assert normal>0;seed=seed/normal*(1+1e-5);assert float(seed.max())<lp.wmax and float(system.cost@seed)<lp.cap;idx=np.arange(lp.K,dtype=np.int32);lp.h.changeColsBounds(lp.K,idx,seed,seed);lp._dirty=True;M=lp.solve();assert lp.status=='Optimal',lp.status;print('SEED '+json.dumps(dict(M=M,normalization=normal,rows=lp.nrows,columns=lp.K,cpu=time.process_time()-start)),flush=True);lp.h.changeColsBounds(lp.K,idx,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.lex_enabled=True;capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=False
    try:status,M,info=capped_lp.run_capped(lp,classes[0]['n'],strides=(1,),maxit=a.maxit,t_budget=a.budget,cap_rows=2400,check_every=1,verbose=True,every=1,purge_min=100000000,stall_it=5)
    except capped_lp.LPTimeout as exc:status='LP_TIMEOUT';M=lp._last_obj;info=dict(error=str(exc),M_is_current=False)
    W={i:float(x) for i,x in enumerate(lp.w) if x>0};cost=float(system.cost@lp.w);gammas=[lp._class_min(cl,W,1) for cl in classes];surplus=float(sum(cl['n']*g for cl,g in zip(classes,gammas))-cost)
    out=dict(type='physical_angle_wall_pair_rank_lp_v1',evidence='NUMERISCH',source=a.state,status=status,M=float(M),need=classes[0]['n'],cost=cost,true_minima=list(map(float,gammas)),true_surplus=surplus,physical_case_numerically_excluded=surplus>cost*1e-5,whole_test_node_closed=False,rows=lp.nrows,columns=lp.K,cpu=time.process_time()-start,info=info,cap_dual=lp.primary_cap_dual,max_active_weight_bound_dual=lp.primary_bound_dual)
    save=dict(st,classes=classes,sourceclasses=sc,placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M),rank_report=out);pickle.dump(save,open(Path('state',a.tag+'.pkl'),'wb'));Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
