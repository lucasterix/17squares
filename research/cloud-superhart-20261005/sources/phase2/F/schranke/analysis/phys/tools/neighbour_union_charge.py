"""NUMERISCH: gemeinsame Ladung endlicher Posegruppen mit Lage/Winkel-Kopplung.

Posen eines Winkelbands werden nur innerhalb dieses Bands räumlich gehüllt.
Die Stückvereinigung erhält dadurch die Zuordnung von Lage und Neigung.
"""
import os,sys,json,pickle,time,argparse
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild,capped_lp
from kopt import OrbitSystem
from tied_lp import TiedCappedLP
from interval_lp import make_intervals
from class_pose_cover import T,H,intersections

class UnionLP(TiedCappedLP):
    def sweep(self,iv,box,mirror,W,thr,K=3):
        if len(box)>4 and (iv['a']>box[5] or iv['tb']<box[4]):return []
        return self.sweep_iv(iv,box[:4],W,thr,K)

def main():
    p=argparse.ArgumentParser();p.add_argument('guide');p.add_argument('state');p.add_argument('--weights-state',required=True);p.add_argument('--tag',required=True);p.add_argument('--free-labels',default='1,6,7,8,9,15,16');p.add_argument('--optimize',action='store_true');p.add_argument('--budget',type=float,default=450);p.add_argument('--maxit',type=int,default=50);a=p.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));seed=pickle.load(open(a.weights_state,'rb'));guide=json.load(open(a.guide));grid=json.load(open('data/charge_grid_0_exact_full.json'));free=list(map(int,a.free_labels.split(','))) if a.free_labels else [];order=[9]+[i for i in range(17) if i!=9];classes=[];sources=[];full=make_intervals(0,H,F(st['width']))
    for iv in full:iv['tb']=iv['b']
    for label in order:
        ci=guide['selected_assignment'][label][0];parent=st['classes'][ci];pieces=[];records=[]
        if label in free:pieces=[tuple(float(F(x)) for x in parent['box'])+(F(0),H)];records=[dict(full_source_class=True,box=parent['box'],a='0',b=str(H))]
        else:
            options=guide['slot_choices'][label];bands=sorted({v[1] for v in options})
            for ab in bands:
                sub=[p for p in options if p[1]==ab];assert all(p[0]==ci for p in sub)
                raw=[[T*min(p[2] for p in sub)/40,T*(max(p[2] for p in sub)+1)/40],[T*min(p[3] for p in sub)/40,T*(max(p[3] for p in sub)+1)/40],list(map(F,grid['angle_bounds'][ab]))]
                _,outer=intersections(parent,raw);assert outer is not None
                (x0,x1),(y0,y1),(lo,hi)=outer
                if hi>0:
                    box=[x0,x1,y0,y1];aa,bb=max(lo,F(0)),hi;pieces.append(tuple(map(float,box))+(aa,bb));records.append(dict(band=ab,box=list(map(str,box)),a=str(aa),b=str(bb),reflection=False))
                if lo<0:
                    box=[T-x1,T-x0,y0,y1];aa,bb=max(-hi,F(0)),-lo;pieces.append(tuple(map(float,box))+(aa,bb));records.append(dict(band=ab,box=list(map(str,box)),a=str(aa),b=str(bb),reflection=True))
        classes.append(dict(n=1,name=parent['name']+f'.slot{label}',label=label,box=pieces[0][:4],piece_boxes=pieces,intervals=[dict(iv) for iv in full]));sources.append(dict(label=label,source_class=ci,full_source_class=label in free,pieces=records))
    tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules']);active=np.asarray(seed['active']);system=OrbitSystem(base.xy,[base.orbits[int(i)] for i in active]);lp=UnionLP(system,tbnb.LF,classes,cap=600,wmax=8)
    for cl in classes:cl['boxes']=cl['piece_boxes']
    w=seed['vertex']['w'];W={i:float(v) for i,v in enumerate(w) if v>0};cost=float(system.cost@w);g=[]
    for cl in classes:
        g.append(float(lp._class_min(cl,W,1)));print('FIXED '+json.dumps(dict(label=cl['label'],minimum=g[-1],pieces=len(cl['boxes']),cpu=time.process_time()-start)),flush=True)
    out=dict(evidence='NUMERISCH',source=a.state,guide=a.guide,weights_source=a.weights_state,free_labels=free,order=order,source_slots=sources,fixed=dict(minima=g,cost=cost,surplus=sum(g)-cost),whole_test_node_closed=False)
    if a.optimize and out['fixed']['surplus']<=cost*1e-5:
        batch=[]
        for ci,cl in enumerate(classes):
            for box in cl['boxes']:
                relevant=[iv for iv in cl['ivs'] if iv['a']<=box[5] and box[4]<=iv['tb']]
                for iv in relevant[::max(1,len(relevant)//8)]:
                    for _,q in lp.sweep(iv,box,False,W,1e300,1):batch.append((ci,q,iv['b']))
        lp.add_rows(batch);capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=False
        status,M,info=capped_lp.run_capped(lp,1,maxit=a.maxit,strides=(8,2,1),eps_split=None,t_budget=a.budget,verbose=True,every=5,cap_rows=2000,stall_it=8)
        W={i:float(v) for i,v in enumerate(lp.w) if v>0};vals=[float(lp._class_min(cl,W,1)) for cl in classes];cost=float(system.cost@lp.w);out.update(optimized=dict(status=status,M=float(M),minima=vals,cost=cost,surplus=sum(vals)-cost,full_float_excluded=bool(sum(vals)>cost*(1+1e-5)),info=info));pickle.dump(dict(source=a.state,class_cover=None,guide=a.guide,active=active,source_slots=sources,order=order,classes=classes,placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M)),open(Path('state',a.tag+'.pkl'),'wb'))
    out['cpu']=time.process_time()-start;Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
