"""NUMERISCHER vollständiger Sweep-Pilot einer gültigen neuen Pose-Ladung."""
import argparse,json,os,pickle,sys,time,hashlib
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild,capped_lp
from tied_lp import TiedCappedLP
from pose_feature import PoseFeature,PoseSystem

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('capacity');ap.add_argument('--guide',required=True);ap.add_argument('--tag',default='pose_feature_lp_2');ap.add_argument('--maxit',type=int,default=70);ap.add_argument('--budget',type=float,default=1200);ap.add_argument('--stop-positive',action='store_true');a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));classes=st['classes'];order=st['order'];tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));fcs=[tbnb.fclass(classes[i],st['width']) for i in order]
    feature=PoseFeature(a.capacity,fcs[0]['intervals'],a.guide);pts=list(st['cg_orbits'])+list(st.get('new_points',[]));rules=st['rules'];base,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules);system=PoseSystem(base,feature);lp=TiedCappedLP(system,tbnb.LF,fcs);mu=np.asarray(st['vertex']['mu']);threshold=1e-6*max(1.,float(mu.max()));seen=set();batch=[];boxes=[tbnb.fbox(classes[i]) for i in order]
    for ri,(_,p0,b0) in enumerate(st['placements']):
        if ri>=len(mu) or mu[ri]<=threshold:continue
        for p in tbnb.rot_points(p0):
            for j,ci in enumerate(order):
                if not tbnb.contains(classes[ci],boxes[j],p):continue
                b,th=tbnb._b_of(fcs[j],p[2])
                if b is None:continue
                key=(j,round(float(p[0]),12),round(float(p[1]),12),round(float(th),12))
                if key not in seen:seen.add(key);batch.append((j,(float(p[0]),float(p[1]),float(th)),float(b)))
    rng=np.random.default_rng(2316)
    for j,fc in enumerate(fcs):
        box=fc['box']
        for _ in range(120):
            iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];x0,x1,y0,y1=max(r,box[0]),min(tbnb.LF-r,box[1]),max(r,box[2]),min(tbnb.LF-r,box[3])
            if x0<=x1 and y0<=y1:batch.append((j,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
    lp.add_rows(batch);need=fcs[0]['n'];capped_lp.EARLY_OPEN_ENABLED=a.stop_positive
    if a.stop_positive:os.environ['EARLY_OPEN']='0.001';os.environ['EARLY_OPEN_IT']='3'
    status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(16,4,1),eps_split=None,t_budget=a.budget,verbose=True,every=5,cap_rows=2000,stall_it=8)
    W={i:float(w) for i,w in enumerate(lp.w) if w>0};gammas=[lp._class_min(fc,W,1) for fc in fcs];cw=float(system.cost@lp.w);surplus=float(sum(fc['n']*g for fc,g in zip(fcs,gammas))-cw)
    out=dict(type='pose_feature_lp_pilot_v1',evidence='NUMERISCH',source=a.state,capacity_sha256=feature.sha,guide_sha256=hashlib.sha256(Path(a.guide).read_bytes()).hexdigest(),status=status,M=float(M),old_gap=float(st['vertex']['M']-need),gap=float(M-need),eta=float(lp.w[-1]),true_minima=list(map(float,gammas)),true_surplus=surplus,whole_node_numerically_excluded=bool(surplus>cw*1e-5),cpu=time.process_time()-start,info=info,full_test_node_verified_exact=False)
    assert all(c.isalnum() or c in '_-' for c in a.tag)
    pickle.dump(dict(meta=st['meta'],classes=classes,order=order,width=st['width'],placements=lp.placements,vertex=dict(w=lp.w,G=lp.G,mu=lp.mu,M=M,status=lp.status),base_points=pts,rules=rules,capacity=a.capacity,guide=a.guide,report=out),open(S/'state'/(a.tag+'.pkl'),'wb'))
    (S/'data'/(a.tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
