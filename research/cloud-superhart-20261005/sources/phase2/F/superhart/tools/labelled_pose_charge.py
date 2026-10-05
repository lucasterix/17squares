"""NUMERISCH: volle Ladungsminima siebzehn räumlich gebundener Poseslots.

Die Ladung ist D4-invariant. Negative Halbwinkel werden nur zur Auswertung
der einzelnen Ladung an x=T-x gespiegelt; dies faltet keine Packungsgeometrie.
"""
import argparse, copy, hashlib, json, os, pickle, sys, time
from fractions import Fraction as F
from pathlib import Path
import numpy as np

S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import outer_bounds, T
from interval_lp import make_intervals
from tied_lp import TiedCappedLP
from kopt import OrbitSystem
import tbnb, sysbuild, capped_lp


def build(cover, state, width, free_labels=(), cap=240, wmax=4):
    bounds=outer_bounds(cover);classes=[];source=[]
    # Ein mid-Slot normiert das LP. Corner wird nie normiert.
    order=[9]+[i for i in range(17) if i!=9]
    assert cover['classes'][cover['slots'][9]['class']]['name'].startswith('mid')
    for label in order:
        (x0,x1),(y0,y1),(a,b)=bounds[3*label:3*label+3]
        ci=cover['slots'][label]['class'];name=cover['classes'][ci]['name']
        if label in free_labels:
            parent=cover['classes'][ci];x0,x1,y0,y1=map(F,parent['box'])
            assert parent['k0']==0 and parent['k1']==2486 and parent['signs']==[1]
            a,b=F(0),F(20711,50000)
        pieces=[]
        if b>=0:
            lo=max(a,F(0));hi=b
            if lo<hi:pieces.append(([x0,x1,y0,y1],lo,hi))
        if a<=0:
            lo=max(-b,F(0));hi=-a
            if lo<hi:pieces.append(([T-x1,T-x0,y0,y1],lo,hi))
        assert pieces, 'degenerate angular slot unsupported in numerical pilot'
        # Eine gemeinsame Winkelhülle ist bei Vorzeichenwechsel etwas größer,
        # bleibt jedoch eine sichere äußere Ladungsdomäne.
        lo=min(p[1] for p in pieces);hi=max(p[2] for p in pieces)
        ivs=make_intervals(lo,hi,width)
        boxes=[tuple(map(float,p[0])) for p in pieces]
        classes.append(dict(name=f'{name}.slot{label}',n=1,box=boxes[0],intervals=ivs,piece_boxes=boxes,label=label))
        source.append(dict(label=label,source_class=ci,full_source_class=label in free_labels,pieces=[dict(box=list(map(str,p[0])),a=str(p[1]),b=str(p[2])) for p in pieces],outer_interval=[str(lo),str(hi)]))
    tbnb.init_worker(str(S/'data'/('tbnb_'+state['meta']['fam'])))
    base,_,_=sysbuild.build_system(tbnb.G['S'],list(state['cg_orbits'])+list(state.get('new_points',[])),state['rules'])
    active=np.flatnonzero(np.asarray(state['vertex']['w'])>1e-9)
    system=OrbitSystem(base.xy,[base.orbits[int(i)] for i in active])
    lp=TiedCappedLP(system,tbnb.LF,classes,cap=cap,wmax=wmax)
    for cl in classes:cl['boxes']=cl['piece_boxes']
    return lp,active,source,order


def main():
    p=argparse.ArgumentParser();p.add_argument('cover');p.add_argument('state');p.add_argument('--tag',required=True);p.add_argument('--optimize',action='store_true');p.add_argument('--budget',type=float,default=600);p.add_argument('--maxit',type=int,default=70);p.add_argument('--free-labels',default='');p.add_argument('--cap',type=float,default=240);p.add_argument('--wmax',type=float,default=4);a=p.parse_args()
    free_labels=[] if not a.free_labels else list(map(int,a.free_labels.split(',')));assert len(set(free_labels))==len(free_labels) and all(0<=i<17 for i in free_labels)
    started=time.process_time();cover=json.load(open(a.cover));state=pickle.load(open(a.state,'rb'));lp,active,source,order=build(cover,state,F(state['width']),free_labels,a.cap,a.wmax)
    w=np.asarray(state['vertex']['w'])[active];W={i:float(v) for i,v in enumerate(w) if v>0};cost=float(lp.S.cost@w)
    minima=[]
    for cl in lp.classes:
        val=float(lp._class_min(cl,W,1));minima.append(val)
        print('FIXED '+json.dumps(dict(label=cl['label'],name=cl['name'],minimum=val,intervals=len(cl['ivs']),pieces=len(cl['boxes']),cpu=time.process_time()-started)),flush=True)
    fixed=dict(cost=cost,minima=minima,surplus=sum(minima)-cost,cpu=time.process_time()-started)
    out=dict(type='labelled_pose_charge_numerical_v1',evidence='NUMERISCH',class_cover=a.cover,class_cover_sha256=hashlib.sha256(Path(a.cover).read_bytes()).hexdigest(),source_state=a.state,source_slots=source,order=order,active_orbits=len(active),free_labels=free_labels,fixed=fixed,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2))
    if not a.optimize or fixed['surplus']>cost*1e-5:
        print('RESULT '+json.dumps(out),flush=True);return
    rng=np.random.default_rng(34031);batch=[]
    for ci,cl in enumerate(lp.classes):
        for box in cl['boxes']:
            for _ in range(120):
                iv=cl['ivs'][rng.integers(len(cl['ivs']))];r=iv['rf'];x0,x1,y0,y1=max(r,box[0]),min(lp.L-r,box[1]),max(r,box[2]),min(lp.L-r,box[3])
                if x0<=x1 and y0<=y1:batch.append((ci,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
            # Die ursprüngliche volle Minimumposition jeder Gruppe ist ein
            # besonders relevanter Anfangsschnitt; keine Primalannahme.
            for iv in cl['ivs'][::max(1,len(cl['ivs'])//12)]:
                for _,q in lp.sweep(iv,box,False,W,1e300,1):batch.append((ci,q,iv['b']))
    lp.add_rows(batch);capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=False
    lp.h.setOptionValue('threads',1)
    status,M,info=capped_lp.run_capped(lp,1,maxit=a.maxit,strides=(8,2,1),eps_split=None,t_budget=a.budget,verbose=True,every=5,cap_rows=1200,stall_it=8)
    W={i:float(v) for i,v in enumerate(lp.w) if v>0};vals=[float(lp._class_min(cl,W,1)) for cl in lp.classes];cost=float(lp.S.cost@lp.w)
    out.update(optimized=dict(status=status,M=float(M),minima=vals,cost=cost,surplus=sum(vals)-cost,full_float_group_excluded=bool(sum(vals)>cost*(1+1e-5)),info=info),cpu=time.process_time()-started)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));pickle.dump(dict(source=a.state,class_cover=a.cover,active=active,source_slots=source,order=order,classes=lp.classes,placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M)),open(Path('state',a.tag+'.pkl'),'wb'))
    print('RESULT '+json.dumps(out),flush=True)


if __name__=='__main__':main()
