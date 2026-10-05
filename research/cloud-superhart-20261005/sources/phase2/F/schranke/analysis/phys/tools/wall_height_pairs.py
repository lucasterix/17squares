"""Wandabhängige vollständige Paartrennung, NUM-Sichtung und rationale Proben."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,numba as nb
from wall_height_chain import prod2,product2,T,TF
from bernstein_pose_pairs import angular
from conditional_core_capacity import sha

@nb.njit(cache=True)
def choices(value,hmin,hmax,upper):
    if upper:
        if value<=TF-hmax-1e-10:return [0]
        if value>=TF-hmin+1e-10:return [1]
    else:
        if value>=hmax+1e-10:return [0]
        if value<=hmin-1e-10:return [1]
    return [0,1]

@nb.njit(cache=True)
def wb(b,axis,upper,mode):
    if mode==0:return b[axis,int(upper)],0
    return (TF,-1) if upper else (0.,1)

@nb.njit(cache=True)
def witness(I,J):
    records=np.zeros((8,5),np.int8)
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh]);ho=(C+(1 if al>=0 else -1)*S)/2;ha=(c+(1 if bl>=0 else -1)*s)/2;homin=np.min(ho/D);homax=np.max(ho/D);hamin=np.min(ha/d);hamax=np.max(ha/d);DD=prod2(D,D)
        for edge in range(4):
            option=4*owner+edge;sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);xp=nx[1]>=0;yp=ny[1]>=0;DnX=prod2(D,nx);DnY=prod2(D,ny);HnX=prod2(ho,nx);HnY=prod2(ho,ny);ax=choices(a[0,int(not xp)],homin,homax,not xp);bx=choices(b[0,int(xp)],hamin,hamax,xp);ay=choices(a[1,int(not yp)],homin,homax,not yp);by=choices(b[1,int(yp)],hamin,hamax,yp);found=False
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=(sig*c-tau*s)/2;ry=(sig*s+tau*c)/2
                for xa in ax:
                    for xb in bx:
                        for ya in ay:
                            for yb in by:
                                mx0,kx0=wb(a,0,not xp,xa);mx1,kx1=wb(b,0,xp,xb);my0,ky0=wb(a,1,not yp,ya);my1,ky1=wb(b,1,yp,yb);upper=-1e100
                                for k in range(5):
                                    for l in range(3):
                                        v=-DD[k]*d[l]/2+DnX[k]*(rx[l]+d[l]*(mx1-mx0)+kx1*ha[l])-kx0*HnX[k]*d[l]+DnY[k]*(ry[l]+d[l]*(my1-my0)+ky1*ha[l])-ky0*HnY[k]*d[l];upper=max(upper,v)
                                if upper< -1e-7:records[option]=np.array([vertex,xa,xb,ya,yb],np.int8);found=True;break
                            if found:break
                        if found:break
                    if found:break
                if found:break
            if not found:return False,records
    return True,records

@nb.njit(cache=True)
def screen(boxes,classes,live,G,mode):
    pairs=[];records=[];tested=0
    for ii in range(len(live)):
        i=live[ii]
        for jj in range(ii):
            j=live[jj]
            if G[i,j]:continue
            if mode==0 and classes[i]!=0 and classes[j]!=0:continue
            if mode==1 and classes[i]>=3 and classes[j]>=3:continue
            dx=max(0.,boxes[i,0,0]-boxes[j,0,1],boxes[j,0,0]-boxes[i,0,1]);dy=max(0.,boxes[i,1,0]-boxes[j,1,1],boxes[j,1,0]-boxes[i,1,1])
            if dx*dx+dy*dy>=2.+1e-9:continue
            tested+=1;ok,r=witness(boxes[j],boxes[i])
            if ok:pairs.append((j,i));records.append(r)
    return pairs,records,tested

def bound(box,axis,upper,mode):
    assert type(mode) is int and mode in [0,1]
    if mode==0:return box[axis][int(upper)],0
    return (T,-1) if upper else (F(0),1)

def exact(I,J,records):
    out=[]
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);ho=[(x+(1 if a[2][0]>=0 else -1)*y)/2 for x,y in zip(C,S)];ha=[(x+(1 if b[2][0]>=0 else -1)*y)/2 for x,y in zip(c,s)];DD=product2(D,D)
        for edge in range(4):
            option=4*owner+edge;vertex,xa,xb,ya,yb=map(int,records[option]);assert 0<=vertex<4;sg=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sg*v for v in nx];ny=[sg*v for v in ny];xp=nx[1]>=0;yp=ny[1]>=0;mx0,kx0=bound(a,0,not xp,xa);mx1,kx1=bound(b,0,xp,xb);my0,ky0=bound(a,1,not yp,ya);my1,ky1=bound(b,1,yp,yb);DnX=product2(D,nx);DnY=product2(D,ny);HnX=product2(ho,nx);HnY=product2(ho,ny);sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=[(sig*v-tau*w)/2 for v,w in zip(c,s)];ry=[(sig*w+tau*v)/2 for v,w in zip(c,s)];upper=max(-DD[k]*d[l]/2+DnX[k]*(rx[l]+d[l]*(mx1-mx0)+kx1*ha[l])-kx0*HnX[k]*d[l]+DnY[k]*(ry[l]+d[l]*(my1-my0)+ky1*ha[l])-ky0*HnY[k]*d[l] for k in range(5) for l in range(3))
            if upper>=0:return None
            out.append(dict(option=option,vertex=vertex,bound_modes=[xa,xb,ya,yb],upper=str(upper)))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('--tag',required=True);p.add_argument('--mode',choices=['corner','frame','all'],default='corner');p.add_argument('--exact-limit',type=int,default=50);p.add_argument('--verify');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']]
    if a.verify:
        q=json.load(open(a.verify));assert q['type']=='unit_wall_tensor_pair_conflicts_v1' and q['domains_sha256']==sha(a.domains) and q['whole_test_node_closed'] is False and F(q['T'])==T
        seen=set()
        for rec in q['pairs']:
            i,j=rec['pair'];assert type(i) is int and type(j) is int and 0<=i<j<len(raw) and (i,j) not in seen;seen.add((i,j));assert all(b[2][0]>=0 or b[2][1]<=0 for b in [raw[i],raw[j]]);assert all(abs(t)<F(1,2) for b in [raw[i],raw[j]] for t in b[2]);assert [r['option'] for r in rec['directions']]==list(range(8));r=[[v['vertex']]+v['bound_modes'] for v in rec['directions']];assert exact(raw[i],raw[j],r)==rec['directions']
        out=dict(status='PASS_EXACT_UNIT_WALL_PAIR_CONFLICTS',certificate_sha256=sha(a.verify),pairs=len(seen),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    G=np.load(a.graph)['graph'];live=np.asarray([i for i in range(len(raw)) if i not in set(d['empty_indices'])],np.int32);cl=np.asarray(d['pose_classes'],np.int32)[:,0];pairs,records,tested=screen(np.asarray(raw,float),cl,live,G,['corner','frame','all'].index(a.mode));elapsed=time.process_time()-start;pairids=np.asarray(pairs,np.int32).reshape(-1,2);witnesses=np.asarray(records,np.int8).reshape(-1,8,5);npz=Path('state',a.tag+'_witnesses.npz');np.savez_compressed(npz,pairs=pairids,witnesses=witnesses)
    for i,j in pairs:G[i,j]=G[j,i]=1
    graph=Path('state',a.tag+'_graph.npz');np.savez_compressed(graph,graph=G);proved=[];failed=[]
    for idx,(i,j) in enumerate(pairs[:a.exact_limit]):
        r=exact(raw[i],raw[j],records[idx])
        if r is None:failed.append([int(i),int(j)])
        else:proved.append(dict(pair=[int(i),int(j)],directions=r))
    exactfile=Path('data',a.tag+'_exact.json');exactfile.write_text(json.dumps(dict(type='unit_wall_tensor_pair_conflicts_v1',T=str(T),domains=a.domains,domains_sha256=sha(a.domains),pairs=proved,whole_test_node_closed=False),indent=2));out=dict(type='unit_wall_tensor_pair_conflicts_numerical_v1',evidence='NUMERISCH: vollständige Float-Sichtung, rationale Stichprobe',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),mode=a.mode,pairs_tested=tested,new_conflicts=len(pairs),graph=str(graph),graph_sha256=sha(graph),witnesses=str(npz),witnesses_sha256=sha(npz),sample_certificate=str(exactfile),sample_certificate_sha256=sha(exactfile),sample_pairs=len(proved),sample_failed=failed,screen_cpu=elapsed,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
