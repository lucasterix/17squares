"""NUMERISCHE Zuordnung nahe Zensus, anschließend unabhängig definierte Karte.

Eine diskrete Zuordnung ist keine tatsächliche Packung. Die rationale
Karte kann unabhängig davon exakt als lokaler Ausschluss geprüft werden.
"""
import os,sys,json,math,time,argparse,hashlib
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
from scipy.optimize import linear_sum_assignment
from poly_chart import source_ref,T
from pose_cell_cover import universal_overlap

def main():
    ap=argparse.ArgumentParser();ap.add_argument('grid');ap.add_argument('--index',type=int,required=True);a=ap.parse_args();start=time.process_time();p=Path(a.grid);d=np.load(p);lower=d['charge_lower'];counts=d['counts'];gamma=d['gamma'];edges=d['angle_edges'];L=float(d['L']);N=lower.shape[-1];step=L/N;assign=np.array(np.nonzero(lower<1e299)).T.astype(int);ref,origin=source_ref(a.index);Q=np.asarray(ref,float);angles=2*np.arctan(Q[:,2]);angles=(angles+math.pi/4)%(math.pi/2)-math.pi/4;centers=np.c_[(assign[:,2]+.5)*step,(assign[:,3]+.5)*step];phi=(edges[assign[:,1]]+edges[assign[:,1]+1])/2;slots=[ci for ci,n in enumerate(counts) for _ in range(n)];cost=np.zeros((17,len(counts)));best=np.zeros((17,len(counts)),int)
    for i in range(17):
        delta=(phi-angles[i]+math.pi/4)%(math.pi/2)-math.pi/4;dist=np.sum((centers-Q[i,:2])**2,axis=1)+.5*delta**2
        for ci in range(len(counts)):
            ids=np.nonzero(assign[:,0]==ci)[0];j=ids[np.argmin(dist[ids])];cost[i,ci]=dist[j];best[i,ci]=j
    rows,cols=linear_sum_assignment(cost[:,slots]);selected=[int(best[i,slots[j]]) for i,j in zip(rows,cols)];P=assign[selected];boxes=[];center=[];rad=[]
    for ci,ab,ix,iy in P:
        x0,x1=T*int(ix)/N,T*int(ix+1)/N;y0,y1=T*int(iy)/N,T*int(iy+1)/N;tl=F(math.floor(math.tan(edges[ab]/2)*10**9),10**9);th=F(math.ceil(math.tan(edges[ab+1]/2)*10**9),10**9);boxes.append([[float(x0),float(x1)],[float(y0),float(y1)],[float(tl),float(th)]]);center.extend([(x0+x1)/2,(y0+y1)/2,(tl+th)/2]);rad.extend([(x1-x0)/2,(y1-y0)/2,(th-tl)/2])
    bad=[[i,j] for i in range(17) for j in range(i+1,17) if universal_overlap(boxes[i],boxes[j])];excess=float(sum(max(0,lower[tuple(v)]-gamma[v[0]]) for v in P));gap=float(d['gap']);valid=not bad and excess<=gap+.0005;tag=p.stem+'_guide';out=dict(type='pose_grid_guided_assignment_v1',evidence='NUMERISCH',index=a.index,grid_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),guide=origin,selected_assignment=P.tolist(),selected_variable_indices=selected,universally_conflicting_pairs=bad,excess_lower_sum=excess,gap=gap,numerically_valid_discrete_assignment=valid,is_actual_packing=False,maximum_center_distance=float(np.max(np.linalg.norm(centers[selected]-Q[:,:2],axis=1))),cpu=time.process_time()-start,whole_test_node_closed=False);(S/'data'/(tag+'.json')).write_text(json.dumps(out,indent=2));chart=dict(labels=list(range(17)),center=list(map(str,center)),radii=list(map(str,rad)),orders=[],source=dict(grid=str(p.resolve()),grid_sha256=out['grid_sha256'],assignment=str(S/'data'/(tag+'.json')),role='numerische Zuordnung; rationale Kartenbox unabhängig definiert'))
    (S/'data'/(tag+'_chart_input.json')).write_text(json.dumps(chart,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
