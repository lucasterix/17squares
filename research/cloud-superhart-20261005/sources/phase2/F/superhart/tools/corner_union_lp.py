"""NUMERISCHER Pilot: Neuoptimierung auf bewiesenen winkelabhängigen Domänen.

Nur c=4: keine Randzählfälle. Intervalle werden im Zweifel erweitert, nie
unerlaubt verengt. Kein Standard-Blattzertifikat wird für diesen Zustand behauptet.
"""
import argparse,json,os,pickle,sys,time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
os.environ['FAST_SEP']='0'
from corner_angle_eval import table
import tbnb,sysbuild,capped_lp
from tied_lp import TiedCappedLP

class UnionLP(TiedCappedLP):
    def sweep(self,iv,box,mirror,W,thr,K=3):
        return self.sweep_iv(iv,iv.get('center_box',box),W,thr,K)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--maxit',type=int,default=80);ap.add_argument('--budget',type=float,default=900);a=ap.parse_args()
    start=time.process_time();st=pickle.load(open(a.state,'rb'));classes=st['classes'];bands=table();T=F('4675530093604551/1000000000000000')
    assert sum(c['n'] for c in classes if c['name'].startswith('corner'))==4
    tbnb.init_worker(str(S/'data/tbnb_f9_c4'));order=st['order'];fcs=[tbnb.fclass(classes[i],st['width']) for i in order]
    for fc,ci in zip(fcs,order):
        if not classes[ci]['name'].startswith('mid'):continue
        for iv in fc['intervals']:
            lo,hi=F(iv['a']),F(iv['tb']);cuts=sorted({lo,hi}|{v[k] for v in bands for k in ['lo','hi'] if lo<v[k]<hi})
            radius=min(max(v['radius'] for v in bands if v['lo']<=l and r<=v['hi']) for l,r in zip(cuts,cuts[1:]))
            box=fc['box'];iv['center_box']=(max(box[0],float(radius)),min(box[1],float(T-radius)),box[2],box[3]);iv['corner_radius']=str(radius)
    pts=list(st['cg_orbits'])+list(st.get('new_points',[]));rules=st['rules'];system,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules)
    lp=UnionLP(system,tbnb.LF,fcs);lp.h.setOptionValue('threads',1)
    mu=np.asarray(st['vertex']['mu']);threshold=1e-6*max(1,float(mu.max()));seen=set();batch=[]
    boxes=[tbnb.fbox(classes[i]) for i in order]
    for ri,(_,p0,b0) in enumerate(st['placements']):
        if ri>=len(mu) or mu[ri]<=threshold:continue
        for p in tbnb.rot_points(p0):
            for j,ci in enumerate(order):
                if not tbnb.contains(classes[ci],boxes[j],p):continue
                bb,th=tbnb._b_of(fcs[j],p[2])
                if bb is None:continue
                # Find the interval selected by the existing midpoint convention.
                iv=min(fcs[j]['intervals'],key=lambda v:abs(v.get('theta',2*np.arctan(float(v['t'])))-th))
                bx=iv.get('center_box',fcs[j]['box'])
                if not (bx[0]-1e-12<=p[0]<=bx[1]+1e-12 and bx[2]-1e-12<=p[1]<=bx[3]+1e-12):continue
                key=(j,round(float(p[0]),12),round(float(p[1]),12),round(float(th),12))
                if key not in seen:seen.add(key);batch.append((j,(float(p[0]),float(p[1]),float(th)),float(bb)))
    rng=np.random.default_rng(214)
    for j,fc in enumerate(fcs):
        for _ in range(120):
            iv=fc['intervals'][rng.integers(len(fc['intervals']))];r=iv['rf'];bx=iv.get('center_box',fc['box']);x0,x1,y0,y1=max(r,bx[0]),min(tbnb.LF-r,bx[1]),max(r,bx[2]),min(tbnb.LF-r,bx[3])
            if x0<=x1 and y0<=y1:batch.append((j,(rng.uniform(x0,x1),rng.uniform(y0,y1),iv['theta']),iv['b']))
    lp.add_rows(batch);need=fcs[0]['n'];capped_lp.FAST_SEP=False;capped_lp.EARLY_OPEN_ENABLED=False
    status,M,info=capped_lp.run_capped(lp,need,maxit=a.maxit,strides=(16,4,1),eps_split=None,t_budget=a.budget,verbose=True,every=5,cap_rows=2000,stall_it=8)
    W={i:float(w) for i,w in enumerate(lp.w) if w>0};gammas=[lp._class_min(fc,W,1) for fc in fcs];cw=float(lp.S.cost@lp.w)
    out=dict(evidence='NUMERISCH',status=status,M=float(M),old_gap=float(st['vertex']['M']-need),gap=float(M-need),true_minima=list(map(float,gammas)),true_surplus=float(sum(fc['n']*g for fc,g in zip(fcs,gammas))-cw),cpu=time.process_time()-start,info=info,whole_node_numerically_excluded=bool(sum(fc['n']*g for fc,g in zip(fcs,gammas))>cw*(1+1e-5)))
    (S/'data/corner_union_lp_2.json').write_text(json.dumps(out,indent=2));pickle.dump(dict(source=a.state,fcs=fcs,order=order,placements=lp.placements,w=lp.w,G=lp.G,mu=lp.mu),open(S/'state/corner_union_lp_2.pkl','wb'));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
