"""Quadratische Tensor-Bernstein-Schranken sämtlicher acht Paartrennrichtungen.
Float-Vorselektion, anschließend ausschließlich rationale neue Konflikte.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,numba as nb
from conditional_core_capacity import sha

def angular(lo,hi):
    return [1+lo*lo,1+lo*hi,1+hi*hi],[1-lo*lo,1-lo*hi,1-hi*hi],[2*lo,lo+hi,2*hi]

def exact_witness(A,B,vertices=None):
    assert all(lo<=hi for p in [A,B] for lo,hi in p) and all(max(abs(v) for v in p[2])<1 for p in [A,B])
    result=[]
    for owner in range(2):
        a,b=(A,B) if owner==0 else (B,A);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);dx=[b[0][0]-a[0][1],b[0][1]-a[0][0]];dy=[b[1][0]-a[1][1],b[1][1]-a[1][0]]
        assert a[2][0]>=0 or a[2][1]<=0
        for edge in range(4):
            sign=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sign*v for v in nx];ny=[sign*v for v in ny];x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=None
            opts=range(4) if vertices is None else [vertices[4*owner+edge]]
            for vertex in opts:
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=[(sig*v-tau*w)/2 for v,w in zip(c,s)];ry=[(sig*w+tau*v)/2 for v,w in zip(c,s)];upper=max((x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*rx[l]+ny[k]*ry[l] for k in range(3) for l in range(3));record=dict(vertex=vertex,upper=str(upper))
                if best is None or upper<F(best['upper']):best=record
            if F(best['upper'])>=0:return None
            result.append(best)
    return result

@nb.njit(cache=True)
def numeric_witness(A,B):
    choices=np.empty(8,np.int8)
    for owner in range(2):
        a,b=(A,B) if owner==0 else (B,A);al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh]);dx=np.array([b[0,0]-a[0,1],b[0,1]-a[0,0]]);dy=np.array([b[1,0]-a[1,1],b[1,1]-a[1,0]])
        for edge in range(4):
            sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=1e100;which=-1
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;upper=-1e100
                for k in range(3):
                    for l in range(3):
                        rx=(sig*c[l]-tau*s[l])/2;ry=(sig*s[l]+tau*c[l])/2;v=(x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*rx+ny[k]*ry;upper=max(upper,v)
                if upper<best:best=upper;which=vertex
            if best>=-1e-9:return False,choices
            choices[4*owner+edge]=which
    return True,choices

@nb.njit(cache=True)
def screen(boxes,classes,live,G,mode):
    found=[]
    for ii in range(len(live)):
        i=live[ii]
        for jj in range(ii+1,len(live)):
            j=live[jj]
            if G[i,j]:continue
            if mode==0 and classes[i]!=0 and classes[j]!=0:continue
            if mode==1 and classes[i]!=2 and classes[j]!=2:continue
            dx=max(0.,boxes[j,0,0]-boxes[i,0,1],boxes[i,0,0]-boxes[j,0,1]);dy=max(0.,boxes[j,1,0]-boxes[i,1,1],boxes[i,1,0]-boxes[j,1,1])
            if dx*dx+dy*dy>2.00000001:continue
            ok,which=numeric_witness(boxes[i],boxes[j])
            if ok:found.append((i,j,which))
    return found

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('--tag',required=True);p.add_argument('--mode',choices=['corner','mid','all'],default='corner');p.add_argument('--numerical-only',action='store_true');p.add_argument('--verify');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));boxes=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']]
    if a.verify:
        r=json.load(open(a.verify));assert r['type']=='tensor_bernstein_pose_pair_conflicts_v1' and r['whole_test_node_closed'] is False and r['domains_sha256']==sha(a.domains);seen=set()
        for rec in r['pairs']:
            i,j=rec['pair'];assert 0<=i<j<len(boxes) and (i,j) not in seen;seen.add((i,j));w=exact_witness(boxes[i],boxes[j],[v['vertex'] for v in rec['witnesses']]);assert w is not None and w==rec['witnesses']
        assert len(seen)==r['new_conflicts']
        out=dict(status='PASS_EXACT_TENSOR_BERNSTEIN_PAIR_CONFLICTS',certificate_sha256=sha(a.verify),pairs=len(seen),whole_test_node_closed=False,cpu=time.process_time()-start);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    G=np.load(a.graph)['graph'];live=np.asarray([i for i in range(len(boxes)) if i not in set(d['empty_indices'])],np.int32);cl=np.asarray(d['pose_classes'],np.int32)[:,0];b=np.asarray(boxes,float);candidates=screen(b,cl,live,G,['corner','mid','all'].index(a.mode));screen_cpu=time.process_time()-start;print('SCREEN '+json.dumps(dict(candidates=len(candidates),cpu=screen_cpu)),flush=True);records=[];failed=[]
    if a.numerical_only:
        ids=np.asarray([[i,j] for i,j,w in candidates],np.int32);vertices=np.asarray([w for i,j,w in candidates],np.int8)
        for i,j in ids:G[i,j]=G[j,i]=1
        f=Path('state',a.tag+'_graph.npz');np.savez_compressed(f,graph=G);wfile=Path('state',a.tag+'_witnesses.npz');np.savez_compressed(wfile,pairs=ids,vertices=vertices);r=dict(type='tensor_bernstein_pose_pair_conflicts_numerical_v1',evidence='NUMERISCH; gesamte rationale Prüfung zurückgestellt bis Ganzknoten-G1',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),mode=a.mode,new_conflicts=len(candidates),graph=str(f),graph_sha256=sha(f),witnesses=str(wfile),witnesses_sha256=sha(wfile),screen_cpu=screen_cpu,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(r,indent=2));print('RESULT '+json.dumps(r),flush=True);return
    for i,j,which in candidates:
        w=exact_witness(boxes[i],boxes[j],which.tolist())
        if w is None:failed.append([int(i),int(j)]);continue
        records.append(dict(pair=[int(i),int(j)],witnesses=w));G[i,j]=G[j,i]=1
    f=Path('state',a.tag+'_graph.npz');np.savez_compressed(f,graph=G);r=dict(type='tensor_bernstein_pose_pair_conflicts_v1',evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),mode=a.mode,pairs=records,numeric_candidates=len(candidates),failed_exact_checks=failed,new_conflicts=len(records),graph=str(f),graph_sha256=sha(f),screen_cpu=screen_cpu,cpu=time.process_time()-start,whole_test_node_closed=False);path=Path('data',a.tag+'.json');path.write_text(json.dumps(r,indent=2));print('RESULT '+json.dumps({k:v for k,v in r.items() if k!='pairs'}),flush=True)

if __name__=='__main__':main()
