"""NUMERISCH: echte Kapazität-2-Posemengen (Komplement nicht bipartit).

Nur endliche Quelllagen. Kontinuierliche Posegebiete und exakte Kanten
werden erst nach positiver Bepreisung produziert; kein G1-Blatt.
"""
import os,sys,time,pickle,json,argparse,hashlib
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
from scipy.spatial import cKDTree
import geomlib as gl

def nonbipartite(A,chosen):
    B=~A[np.ix_(chosen,chosen)];np.fill_diagonal(B,False);colors=np.full(len(B),-1,int)
    for seed in range(len(B)):
        if colors[seed]>=0:continue
        colors[seed]=0;todo=[seed]
        for v in todo:
            for u in np.nonzero(B[v])[0]:
                if colors[u]<0:colors[u]=1-colors[v];todo.append(u)
                elif colors[u]==colors[v]:return True
    return False

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--budget',type=float,default=120);ap.add_argument('--seeds',type=int,default=1000);ap.add_argument('--margin',type=float,default=.02);ap.add_argument('--tag');a=ap.parse_args();start=time.process_time();p=Path(a.state);st=pickle.load(open(p,'rb'));Q=gl.symmetrize(st['placements'],st['vertex']['mu'],thr=1e-6);tree=cKDTree(Q[:,:2]);N=len(Q);A=np.zeros((N,N),bool)
    for i,neighbors in enumerate(tree.query_ball_point(Q[:,:2],2**.5)):
        ids=np.array([j for j in neighbors if j!=i],int)
        if len(ids):A[i,ids]=gl.penetration(np.repeat(Q[i:i+1],len(ids),axis=0),Q[ids],half=.5)>a.margin
    assert np.all(A==A.T);rng=np.random.default_rng(667+a.index);top=np.argsort(-Q[:,4]);best_any=(0.,[]);best_true=(0.,[]);tested=0
    for iteration in range(a.seeds):
        if time.process_time()-start>a.budget:break
        seed=int(top[iteration%min(150,N)]);eligible=np.nonzero((~A[seed])&(np.linalg.norm(Q[:,:2]-Q[seed,:2],axis=1)<2.8)&(np.arange(N)!=seed))[0]
        if not len(eligible):continue
        second=int(eligible[rng.integers(len(eligible))]);chosen=[seed,second];cand=(A[seed]|A[second]).copy();cand[seed]=cand[second]=False;score=Q[:,4]*(1+rng.uniform(0,.8,N))
        while np.any(cand):
            pick=int(np.argmax(np.where(cand,score,-1)));previous=list(chosen);chosen.append(pick);cand[pick]=False
            for u in previous:
                if not A[pick,u]:cand&=(A[pick]|A[u])
        mass=float(Q[chosen,4].sum());tested+=1
        B=~A[np.ix_(chosen,chosen)];np.fill_diagonal(B,False)
        assert not any(np.any(B[i]&B[j]) for i,j in zip(*np.nonzero(np.triu(B,1))))
        if mass>best_any[0]:best_any=mass,chosen
        if mass>best_true[0] and nonbipartite(A,chosen):best_true=mass,chosen;print('BEST '+json.dumps(dict(mass=mass,size=len(chosen),iteration=iteration,cpu=time.process_time()-start)),flush=True)
    records=[]
    for kind,(mass,chosen) in [('all',best_any),('non_bipartite_complement',best_true)]:
        edges=[[i,j] for i in range(len(chosen)) for j in range(i+1,len(chosen)) if A[chosen[i],chosen[j]]]
        records.append(dict(kind=kind,source_mass=mass,price_minus_capacity=mass-2,poses=Q[chosen].tolist(),edges=edges,size=len(chosen),source_finite_independence_at_most=2,continuous_capacity_verified=False))
    out=dict(type='finite_pose_capacity2_diagnostic_v1',evidence='NUMERISCH',index=a.index,source=a.state,state_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),sym_support=N,penetration_margin=a.margin,tested=tested,results=records,cpu=time.process_time()-start,whole_test_node_closed=False);tag=a.tag or f'pose_capacity2_probe_{a.index}';(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='results'}),flush=True)
if __name__=='__main__':main()
