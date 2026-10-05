"""NUMERISCH: gewichtete Quelllagen in kontinuierliche Kapazität-2-Boxen überdecken."""
import os,sys,json,time,math,argparse
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools')]
import numpy as np
from pose_cell_cover import universal_overlap

def witness_triple(A):
    B=~A.copy();np.fill_diagonal(B,False)
    for i in range(len(B)):
        for j in np.nonzero(B[i,i+1:])[0]+i+1:
            k=np.nonzero(B[i]&B[j])[0]
            if len(k):return i,int(j),int(k[0])
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('probe');ap.add_argument('--drop-mass',type=float,default=.02);ap.add_argument('--max-cells',type=int,default=400);ap.add_argument('--pad',type=float,default=.001);ap.add_argument('--tilt-pad',type=float,default=.0005);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.loads(Path(a.probe).read_text());r=next(x for x in d['results'] if x['kind']=='non_bipartite_complement');Q=np.asarray(r['poses'],float);theta=Q[:,2].copy();theta[theta<-.65]+=math.pi/2;points=np.c_[(Q[:,0]+Q[:,1])/2,(Q[:,1]-Q[:,0])/2,np.tan(theta/2)];mass=Q[:,4];keep=np.ones(len(Q),bool);dropped=0.
    for i in np.argsort(mass):
        if dropped+mass[i]>a.drop_mass:break
        keep[i]=False;dropped+=mass[i]
    points=points[keep];mass=mass[keep];groups=[np.arange(len(points))];failure=None
    def box(ids):
        P=points[ids];pad=np.array([a.pad,a.pad,a.tilt_pad]);return np.c_[P.min(axis=0)-pad,P.max(axis=0)+pad]
    while True:
        boxes=[box(ids) for ids in groups];bad=next((i for i,b in enumerate(boxes) if not universal_overlap(b,b,True)),None);A=np.eye(len(groups),dtype=bool)
        if bad is None:
            for i in range(len(groups)):
                for j in range(i+1,len(groups)):A[i,j]=A[j,i]=universal_overlap(boxes[i],boxes[j],True)
            triple=witness_triple(A)
            if triple is None:break
            bad=max(triple,key=lambda i:np.max(np.ptp(points[groups[i]],axis=0)*np.array([1,1,1.5])) if len(groups[i])>1 else -1)
        if len(groups)>=a.max_cells or len(groups[bad])<=1:failure=dict(group=int(bad),cells=len(groups));break
        ids=groups.pop(bad);axis=int(np.argmax(np.ptp(points[ids],axis=0)*np.array([1,1,1.5])));ids=ids[np.argsort(points[ids,axis])];mid=len(ids)//2;groups.extend([ids[:mid],ids[mid:]])
        if len(groups)%25==0:print('SPLIT '+json.dumps(dict(cells=len(groups),cpu=time.process_time()-start)),flush=True)
    rational=[]
    for b,ids in zip(boxes,groups):
        bounds=[[str(F(math.floor(lo*10**9),10**9)),str(F(math.ceil(hi*10**9),10**9))] for lo,hi in b];rational.append(dict(bounds=bounds,source_mass=float(mass[ids].sum()),source_points=len(ids)))
    edges=[[i,j] for i in range(len(A)) for j in range(i+1,len(A)) if A[i,j]] if failure is None else []
    out=dict(type='pose_capacity2_boxes_candidate_v1',evidence='NUMERISCH',index=d['index'],source=a.probe,center_matrix=[[1,-1],[1,1]],cells=rational,edges=edges,float_capacity_at_most_two=failure is None,failure=failure,source_mass=float(mass.sum()),source_points=len(points),dropped_mass=dropped,cpu=time.process_time()-start,whole_test_node_closed=False);(S/'data'/(a.tag+'.json')).write_text(json.dumps(out,indent=2));guide=dict(results=[dict(margin=.02,poses=Q[keep].tolist())]);(S/'data'/(a.tag+'_guide.json')).write_text(json.dumps(guide));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['cells','edges']}),flush=True)
if __name__=='__main__':main()
