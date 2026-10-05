"""NUMERISCH: volle Winkelkette, konservative Winkel-/Lagekachelvereinigung.

Rationale Replay-Erzeugung fehlt noch. Kein G1-/G2-Zertifikat.
"""
import os,sys,time,json,pickle,argparse,math
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,numba as nb,tbnb,sysbuild
from charge_sublevel import enumerate_interval

@nb.njit(cache=True)
def raster(cells,c,s,step,N,box):
    out=np.full((N,N),1e300)
    for row in cells:
        x0=max(box[0],c*row[0]-s*row[3]);x1=min(box[1],c*row[1]-s*row[2]);y0=max(box[2],s*row[0]+c*row[2]);y1=min(box[3],s*row[1]+c*row[3])
        if x0>x1 or y0>y1:continue
        # Geschlossene Kacheln: auch die Nachbarkachel bei exakter Gittergrenze.
        ix0=max(0,int(math.ceil(x0/step))-1);ix1=min(N-1,int(math.floor(x1/step)));iy0=max(0,int(math.ceil(y0/step))-1);iy1=min(N-1,int(math.floor(y1/step)))
        for ix in range(ix0,ix1+1):
            for iy in range(iy0,iy1+1):out[ix,iy]=min(out[ix,iy],row[4])
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--grid',type=int,default=40);ap.add_argument('--angle-bins',type=int,default=18);ap.add_argument('--stride',type=int,default=1);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));system,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules']);W={i:float(w) for i,w in enumerate(st['vertex']['w']) if w>0};G=st['vertex']['G'];cost=float(system.cost@st['vertex']['w']);gap=cost-sum(st['classes'][ci]['n']*G[j] for j,ci in enumerate(st['order']));N=a.grid;step=tbnb.LF/N;C=len(st['classes']);grid=np.full((C,a.angle_bins,N,N),1e300);stats=[];overflow=False
    edges=np.linspace(-math.pi/4,math.pi/4,a.angle_bins+1)
    for j,ci in enumerate(st['order']):
        cl=st['classes'][ci];fc=tbnb.fclass(cl,st['width']);nrect=0;canonical=np.full((a.angle_bins,N,N),1e300)
        for k in range(0,len(fc['intervals']),a.stride):
            iv=fc['intervals'][k];cells,ov=enumerate_interval(system,W,tbnb.LF,iv,fc['box'],float(G[j]+gap+.0001));overflow|=ov;nrect+=len(cells);r=raster(cells,math.cos(iv['theta']),math.sin(iv['theta']),step,N,np.asarray(fc['box']));lo=2*math.atan(float(iv['a']));hi=min(math.pi/4,2*math.atan(float(iv['tb'])))
            for sign in [1,-1]:
                l,h=(lo,hi) if sign>0 else (-hi,-lo);rr=r if sign>0 else r[::-1,:]
                bins=np.nonzero((edges[:-1]<=h)&(edges[1:]>=l))[0]
                for ab in bins:
                    rotated=rr
                    for _ in range(4):grid[ci,ab]=np.minimum(grid[ci,ab],rotated);rotated=np.rot90(rotated)
                if sign>0:
                    for ab in bins:canonical[ab]=np.minimum(canonical[ab],r)
        row=dict(name=cl['name'],n=cl['n'],intervals=math.ceil(len(fc['intervals'])/a.stride),arrangement_rectangles=nrect,canonical_pose_tiles=int((canonical<1e299).sum()),physical_pose_tiles=int((grid[ci]<1e299).sum()),canonical_union_position_tiles=int(np.any(canonical<1e299,axis=0).sum()));stats.append(row);print(json.dumps(row),flush=True)
    tag=f'charge_pose_grid_{a.index}_g{N}_a{a.angle_bins}_s{a.stride}';np.savez_compressed(S/'state'/(tag+'.npz'),charge_lower=grid,counts=np.array([cl['n'] for cl in st['classes']]),gamma=np.array([G[st['order'].index(ci)] for ci in range(C)]),angle_edges=edges,L=tbnb.LF,gap=gap)
    report=dict(type='charge_pose_grid_numerical_cover_v1',evidence='NUMERISCH',index=a.index,source=a.state,grid=N,angle_bins=a.angle_bins,stride=a.stride,full_angle_chain=a.stride==1,export_overflow=overflow,uses_float_weights_and_gamma=True,classes=stats,total_physical_pose_tiles=int((grid<1e299).sum()),gap=gap,budget=cost,cpu=time.process_time()-start,whole_test_node_closed=False,verified_exact=False);(S/'data'/(tag+'.json')).write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps(report),flush=True)
if __name__=='__main__':main()
