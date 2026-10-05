"""NUMERISCH: direkte Pose-Cliquen nach Regel-CG, keine neue CG-Runde.

Eine spätere gültige Spalte braucht ein kontinuierliches, exakt geprüftes
Posegebiet. Die hier gefundene endliche Clique ist nur ein Suchzeuge.
"""
import argparse,hashlib,json,os,pickle,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import geomlib as gl

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--seeds',type=int,default=120);a=ap.parse_args()
    start=time.process_time();p=Path(a.state);d=pickle.load(open(p,'rb'));Q=gl.symmetrize(d['placements'],d['vertex']['mu'],thr=1e-6);tree=cKDTree(Q[:,:2]);nbr=tree.query_ball_point(Q[:,:2],2**.5);best=[]
    order=np.argsort(-Q[:,4]);rng=np.random.default_rng(923+a.index);seeds=list(order[:a.seeds])+list(rng.choice(len(Q),min(a.seeds,len(Q)),replace=False))
    for margin in [0.,.002,.01,.02]:
        cache={}
        def conflict(i):
            if i not in cache:
                J=np.array([j for j in nbr[i] if j!=i],dtype=int)
                cache[i]=set(J[gl.penetration(np.repeat(Q[i:i+1],len(J),axis=0),Q[J],half=.5)>margin].tolist()) if len(J) else set()
            return cache[i]
        top=(-1,[])
        for seed in seeds:
            chosen=[int(seed)];cand=set(conflict(int(seed)))
            while cand:
                j=max(cand,key=lambda j:Q[j,4]);chosen.append(j);cand.intersection_update(conflict(j));cand.discard(j)
            m=float(Q[chosen,4].sum())
            if m>top[0]:top=m,chosen
        chosen=top[1];record=dict(margin=margin,mass=top[0],size=len(chosen),poses=Q[chosen].tolist(),excess_over_source_dual_budget=top[0]-1-float(d['vertex'].get('lam',0.)))
        best.append(record);print(json.dumps({k:v for k,v in record.items() if k!='poses'}),flush=True)
    out=dict(type='finite_pose_clique_diagnostic_v1',evidence='NUMERISCH',index=a.index,state_sha=hashlib.sha256(p.read_bytes()).hexdigest(),sym_support=len(Q),lam=float(d['vertex'].get('lam',0.)),results=best,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',f'pose_clique_probe_{a.index}.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='results'}),flush=True)
if __name__=='__main__':main()
