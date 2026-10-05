"""NUMERISCH: globale neigungsabhängige Wandmarker im ursprünglichen LP.

Die gültige Kapazität folgt aus der unabhängig exakt geprüften
Wandpotentialfamilie. Die vollständige Lagezerlegung ist auf sämtliche
Klassen anwendbar; insbesondere auch auf tiefe Innenquadrate.
"""
import os,sys,time,json,pickle,argparse
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,highspy,tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from tied_lp import TiedCappedLP
from interval_class_lp import IntervalClassLP
from wall_interval_probe import qlower

class MarkerSystem:
    def __init__(self,base,markers):
        self.base=base;self.fs=base.fs;self.orbits=base.orbits+[dict(kind='wall_marker_orbit',images=list(range(8)),budget=1) for _ in markers];self.cost=np.r_[base.cost,np.full(len(markers),8.)]

class MarkerLP(TiedCappedLP):
    def __init__(self,base,L,classes,markers):
        self.base=base;self.coreK=len(base.orbits);self.markers=[(F(D),F(s)) for D,s in markers];self.q={}
        for cl in classes:
            for iv in cl['intervals']:
                key=round(float(iv['theta']),12)
                vals=[qlower(F(iv['a']),F(iv['tb']),D)-F(1,10**10) for D,s in self.markers]
                if key in self.q:assert self.q[key]==vals
                self.q[key]=vals
        self.lastW=None;self.baseW=None
        super().__init__(MarkerSystem(base,markers),L,classes)
    def feature_values(self,p):
        x,y,th=p;depth=[y,self.L-x,self.L-y,x];tangent=[x,y,self.L-x,self.L-y];qs=self.q[round(abs(float(th)),12)];out=[]
        for (D,s),q in zip(self.markers,qs):
            out.append(sum(depth[w]<=float(D) and abs(tangent[w]-site)<=float(q) for w in range(4) for site in [float(s),self.L-float(s)]))
        return out
    def add_rows(self,items):
        if not items:return
        starts=[];idx=[];val=[]
        for ci,p,b in items:
            self.placements.append((ci,p,b));nz,v=self.base.row_sparse(p,b);starts.append(len(idx));idx.extend(nz);val.extend(v)
            for j,q in enumerate(self.feature_values(p)):
                if q:idx.append(self.coreK+j);val.append(float(q))
            idx.append(self.K+ci);val.append(-1.)
        self.h.addRows(len(items),np.full(len(items),float(self.margin)),np.full(len(items),highspy.kHighsInf),len(idx),np.asarray(starts,np.int32),np.asarray(idx,np.int32),np.asarray(val,float));self.nrows+=len(items);self._dirty=True
    def sweep(self,iv,box,mirror,W,thr,K=3):
        if W is not self.lastW:self.lastW=W;self.baseW={k:v for k,v in W.items() if k<self.coreK}
        active=[j for j in range(len(self.markers)) if W.get(self.coreK+j,0)>0]
        if not active:return super().sweep(iv,box,mirror,self.baseW,thr,K)
        r=iv['rf'];box=(max(r,box[0]),min(self.L-r,box[1]),max(r,box[2]),min(self.L-r,box[3]))
        if box[0]>=box[1] or box[2]>=box[3]:return []
        qs=self.q[round(float(iv['theta']),12)];cuts=[{box[0],box[1]},{box[2],box[3]}]
        for j in active:
            D,s=self.markers[j];q=float(qs[j]);D=float(D);s=float(s)
            for v in [D,self.L-D,s-q,s+q,self.L-s-q,self.L-s+q]:
                for axis in range(2):
                    if box[2*axis]<v<box[2*axis+1]:cuts[axis].add(v)
        cuts=list(map(sorted,cuts));out=[]
        for x0,x1 in zip(cuts[0],cuts[0][1:]):
            for y0,y1 in zip(cuts[1],cuts[1][1:]):
                p=((x0+x1)/2,(y0+y1)/2,iv['theta']);values=self.feature_values(p);offset=sum(W.get(self.coreK+j,0)*values[j] for j in active)
                out.extend((v+offset,p) for v,p in super().sweep(iv,(x0,x1,y0,y1),mirror,self.baseW,thr-offset,K))
        return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--depth',default='1');ap.add_argument('--site',default='999999999/1000000000');ap.add_argument('--budget',type=float,default=1200);ap.add_argument('--maxit',type=int,default=30);a=ap.parse_args();start=time.process_time();markers=[(a.depth,a.site)];assert F(4,5)<=F(a.depth)<=F(5,4);st=pickle.load(open(a.state,'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));fcs=[tbnb.fclass(st['classes'][ci],st['width']) for ci in st['order']];base,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules']);parents=[i for i,w in enumerate(st['vertex']['w']) if w>1e-9];base=OrbitSystem(base.xy,[base.orbits[i] for i in parents]);lp=MarkerLP(base,tbnb.LF,fcs,markers);lp.relax(2.);batch=[]
    for mu,row in zip(st['vertex']['mu'],st['placements']):
        if mu>1e-7:batch.append(row)
    rng=np.random.default_rng(881+a.index)
    for ci,cl in enumerate(fcs):
        for _ in range(100):
            iv=cl['intervals'][rng.integers(len(cl['intervals']))];r=iv['rf'];box=cl['box'];x0,x1,y0,y1=max(r,box[0]),min(tbnb.LF-r,box[1]),max(r,box[2]),min(tbnb.LF-r,box[3])
            if x0<=x1 and y0<=y1:batch.append((ci,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
    lp.add_rows(batch);seed=np.r_[np.asarray(st['vertex']['w'])[parents]*(1+1e-5),0.];ids=np.arange(lp.K,dtype=np.int32);lp.h.changeColsBounds(lp.K,ids,seed,seed);lp.h.setOptionValue('presolve','choose');lp._dirty=True;lp.solve();assert lp.status=='Optimal';lp.h.changeColsBounds(lp.K,ids,np.zeros(lp.K),np.full(lp.K,lp.wmax));lp._dirty=True;lp.h.setOptionValue('presolve','off');capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=True;os.environ['EARLY_OPEN']='0.001';os.environ['EARLY_OPEN_IT']='3';need=fcs[0]['n']
    print('SETUP '+json.dumps(dict(index=a.index,columns=lp.K,rows=lp.nrows,markers=markers,old_gap=float(st['vertex']['M']-need))),flush=True)
    try:status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(16,4,1),t_budget=a.budget,verbose=True,every=1,cap_rows=1800,purge_min=100000000)
    except capped_lp.LPTimeout as e:status='LP_TIMEOUT';M=lp._last_obj;info=dict(error=str(e),value_is_current_optimum=False)
    sol=lp.h.getSolution();at=np.nonzero(lp.w>=lp.wmax*(1-1e-3))[0];out=dict(type='global_wall_marker_lp_v1',evidence='NUMERISCH',index=a.index,source=a.state,markers=markers,status=status,M=float(M),need=need,sampled_gap=float(M-need) if status!='LP_TIMEOUT' else None,eta=list(map(float,lp.w[lp.coreK:])),old_gap=float(st['vertex']['M']-need),cap_dual=abs(float(sol.row_dual[0])),max_active_weight_bound_dual=float(np.abs(np.asarray(sol.col_dual)[at]).max()) if len(at) else 0.,binding=bool(lp.binding()),cpu=time.process_time()-start,info=info,whole_test_node_numerically_closed=status=='excluded',verified_exact=False)
    tag=f'global_wall_marker_lp_{a.index}'+('_priced' if a.site!='999999999/1000000000' else '');pickle.dump(dict(source=a.state,parent_orbits=parents,markers=markers,classes=st['classes'],order=st['order'],width=st['width'],placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M),report=out),open(S/'state'/(tag+'.pkl'),'wb'));(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
