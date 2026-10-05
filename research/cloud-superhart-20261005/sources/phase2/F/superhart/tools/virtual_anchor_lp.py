"""NUMERISCH: vollständiges Klassen-LP nach bewiesener Ankersättigung."""
import os,sys,json,pickle,argparse,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild,capped_lp,numpy as np
from tied_lp import TiedCappedLP
from kopt import OrbitSystem
from virtual_anchor_probe import cells,T,D,SITE
from wall_interval_probe import qlower
from fractions import Fraction as F
class AnchorLP(TiedCappedLP):
    def __init__(self,system,L,classes):
        super().__init__(system,L,classes)
        for i,cl in enumerate(self.classes):cl['boxes']=[tuple(cl['box'])+(i,)]
    def sweep(self,iv,box,mirror,W,thr,K=3):
        name=self.classes[box[4]]['name'];pieces=[box[:4]] if name.startswith(('corner','hug')) else cells(iv,box[:4]);out=[]
        for piece in pieces:out.extend(self.sweep_iv(iv,piece,W,thr,K))
        return out
def forbidden(p,ivs):
    iv=ivs[round(abs(float(p[2])),12)];q=float(qlower(F(iv['a']),F(iv['tb']),D)-F(1,10**10));x,y=p[:2];s=float(SITE);Tn=float(T)
    return any(depth<=float(D) and any(abs(tangent-v)<=q for v in [s,Tn-s]) for depth,tangent in [(y,x),(Tn-x,y),(Tn-y,Tn-x),(x,Tn-y)])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--budget',type=float,default=1200);ap.add_argument('--maxit',type=int,default=80);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));assert sum(c['n'] for c in st['classes'] if c['name'].startswith(('corner','hug')))==4;tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));fcs=[dict(tbnb.fclass(st['classes'][i],st['width']),name=st['classes'][i]['name']) for i in st['order']];base,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules']);parents=[i for i,w in enumerate(st['vertex']['w']) if w>1e-9];system=OrbitSystem(base.xy,[base.orbits[i] for i in parents]);lp=AnchorLP(system,float(T),fcs);lp.relax(2.);ivs={round(float(iv['theta']),12):iv for cl in fcs for iv in cl['intervals']};batch=[];dropped=0
    for mu,(ci,p,b) in zip(st['vertex']['mu'],st['placements']):
        if mu<=1e-7:continue
        if not fcs[ci]['name'].startswith(('corner','hug')) and forbidden(p,ivs):dropped+=1;continue
        batch.append((ci,p,b))
    rng=np.random.default_rng(714+a.index)
    for ci,cl in enumerate(fcs):
        box=cl['box']
        for _ in range(150):
            iv=cl['intervals'][rng.integers(len(cl['intervals']))];r=iv['rf'];x0,x1,y0,y1=max(r,box[0]),min(float(T)-r,box[1]),max(r,box[2]),min(float(T)-r,box[3])
            if x0>x1 or y0>y1:continue
            p=(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta'])
            if not cl['name'].startswith(('corner','hug')) and forbidden(p,ivs):continue
            batch.append((ci,p,iv['b']))
    lp.add_rows(batch);ids=np.arange(lp.K,dtype=np.int32);seed=np.asarray(st['vertex']['w'])[parents]*(1+1e-5);lp.h.changeColsBounds(lp.K,ids,seed,seed);lp.h.setOptionValue('presolve','choose');lp._dirty=True;lp.solve();assert lp.status=='Optimal';lp.h.changeColsBounds(lp.K,ids,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.h.setOptionValue('presolve','off');need=fcs[0]['n'];capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=True;os.environ['EARLY_OPEN']='0.001';os.environ['EARLY_OPEN_IT']='3'
    print('SETUP '+json.dumps(dict(index=a.index,columns=lp.K,warm_rows=len(batch),removed_positive_rows=dropped,old_gap=float(st['vertex']['M']-need),cpu=time.process_time()-start)),flush=True)
    try:status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(16,4,1),t_budget=a.budget,verbose=True,every=1,cap_rows=1800,stall_it=6,purge_min=100000000)
    except capped_lp.LPTimeout as e:status='LP_TIMEOUT';M=lp._last_obj;info=dict(error=str(e),value_is_current_optimum=False)
    sol=lp.h.getSolution();at=np.nonzero(lp.w>=lp.wmax*(1-1e-3))[0];out=dict(type='virtual_anchor_classprofile_lp_pilot_v1',evidence='NUMERISCH',index=a.index,source=a.state,status=status,M=float(M),need=need,sampled_gap=float(M-need) if status!='LP_TIMEOUT' else None,old_gap=float(st['vertex']['M']-need),cpu=time.process_time()-start,columns=lp.K,rows=lp.nrows,cap=lp.cap,wmax=lp.wmax,cap_dual=abs(float(sol.row_dual[0])),max_active_weight_bound_dual=float(np.abs(np.asarray(sol.col_dual)[at]).max()) if len(at) else 0.,binding=bool(lp.binding()),info=info,whole_test_node_numerically_closed=status=='excluded',verified_exact=False)
    tag=f'virtual_anchor_lp_{a.index}';pickle.dump(dict(meta=st['meta'],classes=st['classes'],order=st['order'],width=st['width'],placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M),source=a.state,parent_orbits=parents,mask=dict(D=str(D),site=str(SITE)),report=out),open(S/'state'/(tag+'.pkl'),'wb'));(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
