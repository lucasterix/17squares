"""Ganzknoten-Float-LP unter bewiesener Eck-Normalform; kein exakter Blattclaim."""
import os,sys,pickle,json,time,argparse,hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from corner_straighten_eval import restricted_class,NAMES
import tbnb,sysbuild,capped_lp
from tied_lp import TiedCappedLP

def main():
    ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--maxit',type=int,default=100);ap.add_argument('--budget',type=float,default=600);a=ap.parse_args();start=time.process_time()
    proof=S/'data/corner_straighten_018.json';sha=hashlib.sha256(proof.read_bytes()).hexdigest()
    for suffix in ['python','js']:
        p=json.loads(proof.with_name(proof.stem+'_'+suffix+'_verify.json').read_text());assert p['status']=='PASS_EXACT_HIGH_CORNER_STRAIGHTENING' and p['sha256']==sha
    path=S/'state'/(NAMES[a.index]+'.pkl');st=pickle.load(path.open('rb'));tbnb.init_worker(str(S/'data/tbnb_f9_c4'))
    classes=st['classes'];order=st['order'];fcs=[restricted_class(classes[i],st['width']) if classes[i]['name']=='corner' else tbnb.fclass(classes[i],st['width']) for i in order]
    pts=list(st['cg_orbits'])+list(st.get('new_points',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,st['rules']);lp=TiedCappedLP(system,tbnb.LF,fcs);lp.h.setOptionValue('threads',1)
    mu=np.asarray(st['vertex']['mu']);threshold=1e-7*max(1,float(mu.max()));seen=set();batch=[];boxes=[tbnb.fbox(classes[i]) for i in order]
    for ri,(_,p0,b0) in enumerate(st['placements']):
        if ri>=len(mu) or mu[ri]<=threshold:continue
        for p in tbnb.rot_points(p0):
            for j,ci in enumerate(order):
                if not tbnb.contains(classes[ci],boxes[j],p):continue
                bb,th=tbnb._b_of(fcs[j],p[2])
                if bb is None:continue
                key=(j,round(float(p[0]),12),round(float(p[1]),12),round(float(th),12))
                if key not in seen:seen.add(key);batch.append((j,(float(p[0]),float(p[1]),float(th)),float(bb)))
    rng=np.random.default_rng(371+a.index)
    for j,fc in enumerate(fcs):
        for _ in range(160):
            iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];bx=fc['box'];x0,x1,y0,y1=max(r,bx[0]),min(tbnb.LF-r,bx[1]),max(r,bx[2]),min(tbnb.LF-r,bx[3])
            if x0<=x1 and y0<=y1:batch.append((j,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
    lp.add_rows(batch);need=fcs[0]['n'];capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=False
    status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(16,4,1),eps_split=None,t_budget=a.budget,verbose=True,every=5,cap_rows=2000,stall_it=8)
    W={i:float(w) for i,w in enumerate(lp.w) if w>0};gammas=[lp._class_min(fc,W,1) for fc in fcs];cw=float(lp.S.cost@lp.w);surplus=float(sum(fc['n']*g for fc,g in zip(fcs,gammas))-cw)
    out=dict(type='corner_straightening_whole_node_lp_v1',evidence='NUMERISCH',index=a.index,node=NAMES[a.index],proof_sha256=sha,status=status,M=float(M),old_gap=float(st['vertex']['M']-need),gap=float(M-need),true_minima=list(map(float,gammas)),cost=cw,true_surplus=surplus,cpu=time.process_time()-start,info=info,whole_node_numerically_excluded=surplus>cw*1e-5,whole_node_verified_exact=False)
    tag='corner_straighten_lp_'+str(a.index);(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));pickle.dump(dict(source=str(path),fcs=fcs,order=order,placements=lp.placements,w=lp.w,G=lp.G,mu=lp.mu),open(S/'state'/(tag+'.pkl'),'wb'));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
