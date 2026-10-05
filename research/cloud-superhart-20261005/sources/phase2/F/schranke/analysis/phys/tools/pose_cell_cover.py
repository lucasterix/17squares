"""NUMERISCH: kontinuierliche Poseboxen innerhalb einer Konfliktclique finden."""
import argparse,json,math,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np

def trig_range(lo,hi,kind):
    values=[getattr(math,kind)(lo),getattr(math,kind)(hi)];base=0 if kind=='cos' else math.pi/2
    for k in range(math.floor((lo-base)/math.pi),math.ceil((hi-base)/math.pi)+1):
        x=base+k*math.pi
        if lo<=x<=hi:values.append(getattr(math,kind)(x))
    return min(values),max(values)

def prod(a,b):return max(x*y for x in a for y in b)
def universal_overlap(A,B,diagonal=False):
    angles=[tuple(2*math.atan(v) for v in a[2]) for a in [A,B]]
    dx=(B[0][0]-A[0][1],B[0][1]-A[0][0]);dy=(B[1][0]-A[1][1],B[1][1]-A[1][0])
    lo,hi=angles[0][0]-angles[1][1],angles[0][1]-angles[1][0]
    candidates=[lo,hi]+[k*math.pi/2 for k in range(math.floor(lo/(math.pi/2)),math.ceil(hi/(math.pi/2))+1) if lo<=k*math.pi/2<=hi]
    H=.5*(1+min(abs(math.cos(x))+abs(math.sin(x)) for x in candidates))
    for l,r in angles:
        if diagonal:
            phase=math.pi/4
            c=tuple(2**.5*v for v in trig_range(l-phase,r-phase,'cos'))
            s=tuple(2**.5*v for v in trig_range(l-phase,r-phase,'sin'))
        else:c,s=trig_range(l,r,'cos'),trig_range(l,r,'sin')
        for nx,ny in [ (c,s), ((-c[1],-c[0]),(-s[1],-s[0])), ((-s[1],-s[0]),c), (s,(-c[1],-c[0])) ]:
            if prod(nx,dx)+prod(ny,dy)>=H-1e-8:return False
    return True

def main():
    ap=argparse.ArgumentParser();ap.add_argument('probe');ap.add_argument('--margin',type=float,default=.02);ap.add_argument('--drop-mass',type=float,default=.02);ap.add_argument('--max-cells',type=int,default=160);ap.add_argument('--pad',type=float,default=.001);ap.add_argument('--diagonal',action='store_true');ap.add_argument('--tag');a=ap.parse_args();start=time.process_time()
    d=json.loads(Path(a.probe).read_text());record=next(r for r in d['results'] if r['margin']==a.margin);Q=np.array(record['poses']);angles=Q[:,2].copy();angles[angles<-.65]+=math.pi/2
    xy=Q[:,:2] if not a.diagonal else np.c_[(Q[:,0]+Q[:,1])/2,(Q[:,1]-Q[:,0])/2]
    points=np.c_[xy,np.tan(angles/2)];mass=Q[:,4];order=np.argsort(mass);keep=np.ones(len(Q),dtype=bool);dropped=0
    for j in order:
        if dropped+mass[j]>a.drop_mass:break
        keep[j]=False;dropped+=mass[j]
    points=points[keep];mass=mass[keep];cells=[np.arange(len(points))]
    def box(ids):
        pp=points[ids];p=np.array([a.pad,a.pad,a.pad/2]);return np.c_[pp.min(axis=0)-p,pp.max(axis=0)+p]
    failed=None
    while True:
        boxes=[box(ids) for ids in cells];bad=next(((i,j) for i in range(len(cells)) for j in range(i,len(cells)) if not universal_overlap(boxes[i],boxes[j],a.diagonal)),None)
        if bad is None:break
        if len(cells)>=a.max_cells:failed=bad;break
        i=max(bad,key=lambda i:np.max(np.ptp(points[cells[i]],axis=0)*np.array([1,1,1.5])) if len(cells[i])>1 else -1)
        if len(cells[i])<=1:failed=bad;break
        axis=int(np.argmax(np.ptp(points[cells[i]],axis=0)*np.array([1,1,1.5])));ids=cells.pop(i);ids=ids[np.argsort(points[ids,axis])];mid=len(ids)//2;cells.extend([ids[:mid],ids[mid:]])
    rational=[]
    for bx,ids in zip(boxes,cells):
        bounds=[[str(F(math.floor(lo*10**8),10**8)),str(F(math.ceil(hi*10**8),10**8))] for lo,hi in bx];rational.append(dict(bounds=bounds,covered_source_mass=float(mass[ids].sum()),source_points=len(ids)))
    out=dict(type='pose_clique_cells_candidate_v1',evidence='NUMERISCH; exakte Paarprüfung noch erforderlich',index=d['index'],source=str(Path(a.probe).resolve()),nominal_penetration=a.margin,padding=a.pad,center_matrix=[[1,-1],[1,1]] if a.diagonal else [[1,0],[0,1]],cells=rational,float_universal_overlap=failed is None,failed_pair=failed,source_mass=float(mass.sum()),dropped_mass=dropped,cell_count=len(cells),cpu=time.process_time()-start,whole_test_node_closed=False)
    tag=a.tag or f'pose_clique_cells_{d["index"]}'+('_diagonal' if a.diagonal else '');assert all(c.isalnum() or c in '_-' for c in tag)
    dest=Path('data',tag+'.json');dest.write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='cells'}))
if __name__=='__main__':main()
