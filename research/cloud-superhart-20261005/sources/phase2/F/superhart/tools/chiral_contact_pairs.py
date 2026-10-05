"""Winkelgekoppelter Eckkontakt, unter der bewiesenen Ecknormalform.

Die Kontaktgleichung gilt für jeden Punkt der jeweiligen normalisierten
Posendomäne. Am Nullwinkel wird sie nur verwendet, wenn der alternative
Wandkontakt durch die Lagebox unmöglich ist.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,numba as nb
from wall_height_chain import prod2,product2,T,TF
from bernstein_pose_pairs import angular
from conditional_core_capacity import sha

def contact_pin(d,i,b):
    if d['pose_classes'][i][0]!=0:return (-1,0)
    role=d['pose_roles'][i];assert role in [1,2,3]
    lo,hi=b[2]
    if lo>=0 and hi>0:sign=1
    elif hi<=0 and lo<0:sign=-1
    else:return (-1,0)
    sigma=-1 if role in [1,3] else 1
    axis=1 if sign*sigma==1 else 0
    right=role in [1,2] if axis==0 else role in [2,3]
    if lo<=0<=hi:
        other=1-axis;other_right=role in [1,2] if other==0 else role in [2,3]
        wall=T-F(1,2) if other_right else F(1,2)
        if b[other][0]<=wall<=b[other][1]:return (-1,0)
    return axis,int(right)

@nb.njit(cache=True)
def wb(b,pin,axis,upper,mode):
    if mode==0:return b[axis,int(upper)],0
    if mode==1:return (TF,-1) if upper else (0.,1)
    return (TF,-1) if pin[1] else (0.,1)

@nb.njit(cache=True)
def witness(I,J,pi,pj):
    records=np.zeros((8,5),np.int8)
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);pa,pb=(pi,pj) if owner==0 else (pj,pi)
        al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh]);ho=(C+(1 if al>=0 else -1)*S)/2;ha=(c+(1 if bl>=0 else -1)*s)/2;DD=prod2(D,D)
        for edge in range(4):
            option=4*owner+edge;sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);xp=nx[1]>=0;yp=ny[1]>=0;DnX=prod2(D,nx);DnY=prod2(D,ny);HnX=prod2(ho,nx);HnY=prod2(ho,ny);found=False
            ax=[0,1,2] if pa[0]==0 else [0,1];bx=[0,1,2] if pb[0]==0 else [0,1];ay=[0,1,2] if pa[0]==1 else [0,1];by=[0,1,2] if pb[0]==1 else [0,1]
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=(sig*c-tau*s)/2;ry=(sig*s+tau*c)/2
                for xa in ax:
                    for xb in bx:
                        for ya in ay:
                            for yb in by:
                                mx0,kx0=wb(a,pa,0,not xp,xa);mx1,kx1=wb(b,pb,0,xp,xb);my0,ky0=wb(a,pa,1,not yp,ya);my1,ky1=wb(b,pb,1,yp,yb);upper=-1e100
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
def screen(boxes,pins,live,G):
    pairs=[];records=[];tested=0
    for ii in range(len(live)):
        i=live[ii]
        for jj in range(ii):
            j=live[jj]
            if G[i,j] or (pins[i,0]<0 and pins[j,0]<0):continue
            dx=max(0.,boxes[i,0,0]-boxes[j,0,1],boxes[j,0,0]-boxes[i,0,1]);dy=max(0.,boxes[i,1,0]-boxes[j,1,1],boxes[j,1,0]-boxes[i,1,1])
            if dx*dx+dy*dy>=2.+1e-9:continue
            tested+=1;ok,r=witness(boxes[j],boxes[i],pins[j],pins[i])
            if ok:pairs.append((j,i));records.append(r)
    return pairs,records,tested

def bound(box,pin,axis,upper,mode):
    assert type(mode) is int and mode in [0,1,2]
    if mode==0:return box[axis][int(upper)],0
    if mode==1:return (T,-1) if upper else (F(0),1)
    assert pin[0]==axis
    return (T,-1) if pin[1] else (F(0),1)

def exact(I,J,pi,pj,records):
    out=[]
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);pa,pb=(pi,pj) if owner==0 else (pj,pi);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);ho=[(x+(1 if a[2][0]>=0 else -1)*y)/2 for x,y in zip(C,S)];ha=[(x+(1 if b[2][0]>=0 else -1)*y)/2 for x,y in zip(c,s)];DD=product2(D,D)
        for edge in range(4):
            option=4*owner+edge;vertex,xa,xb,ya,yb=map(int,records[option]);assert 0<=vertex<4;sg=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sg*v for v in nx];ny=[sg*v for v in ny];xp=nx[1]>=0;yp=ny[1]>=0;mx0,kx0=bound(a,pa,0,not xp,xa);mx1,kx1=bound(b,pb,0,xp,xb);my0,ky0=bound(a,pa,1,not yp,ya);my1,ky1=bound(b,pb,1,yp,yb);DnX=product2(D,nx);DnY=product2(D,ny);HnX=product2(ho,nx);HnY=product2(ho,ny);sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=[(sig*v-tau*w)/2 for v,w in zip(c,s)];ry=[(sig*w+tau*v)/2 for v,w in zip(c,s)];upper=max(-DD[k]*d[l]/2+DnX[k]*(rx[l]+d[l]*(mx1-mx0)+kx1*ha[l])-kx0*HnX[k]*d[l]+DnY[k]*(ry[l]+d[l]*(my1-my0)+ky1*ha[l])-ky0*HnY[k]*d[l] for k in range(5) for l in range(3))
            if upper>=0:return None
            out.append(dict(option=option,vertex=vertex,bound_modes=[xa,xb,ya,yb],upper=str(upper)))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('--tag',required=True);p.add_argument('--exact-limit',type=int,default=50);p.add_argument('--verify');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']];proof=d['chiral_corner_normalization']['proof'];assert sha(proof)==d['chiral_corner_normalization']['proof_sha256'];pins=[contact_pin(d,i,b) for i,b in enumerate(raw)]
    if a.verify:
        q=json.load(open(a.verify));assert q['type']=='chiral_contact_tensor_pair_conflicts_v1' and q['domains_sha256']==sha(a.domains) and q['whole_test_node_closed'] is False and F(q['T'])==T and q['normalform_proof_sha256']==sha(proof)
        for rec in q['pairs']:
            i,j=rec['pair'];assert 0<=i<j<len(raw);r=[[v['vertex']]+v['bound_modes'] for v in rec['directions']];assert exact(raw[i],raw[j],pins[i],pins[j],r)==rec['directions']
        out=dict(status='PASS_EXACT_CHIRAL_CONTACT_PAIR_CONFLICTS',certificate_sha256=sha(a.verify),pairs=len(q['pairs']),cpu=time.process_time()-start,normalform_required=True,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    G=np.load(a.graph)['graph'];live=np.asarray([i for i in range(len(raw)) if i not in set(d['empty_indices'])],np.int32);pairs,records,tested=screen(np.asarray(raw,float),np.asarray(pins,np.int32),live,G);elapsed=time.process_time()-start;npz=Path('state',a.tag+'_witnesses.npz');np.savez_compressed(npz,pairs=np.asarray(pairs,np.int32).reshape(-1,2),witnesses=np.asarray(records,np.int8).reshape(-1,8,5))
    for i,j in pairs:G[i,j]=G[j,i]=1
    graph=Path('state',a.tag+'_graph.npz');np.savez_compressed(graph,graph=G);proved=[];failed=[]
    for idx,(i,j) in enumerate(pairs[:a.exact_limit]):
        r=exact(raw[i],raw[j],pins[i],pins[j],records[idx])
        if r is None:failed.append([int(i),int(j)])
        else:proved.append(dict(pair=[int(i),int(j)],directions=r))
    exactfile=Path('data',a.tag+'_exact.json');exactfile.write_text(json.dumps(dict(type='chiral_contact_tensor_pair_conflicts_v1',T=str(T),domains=a.domains,domains_sha256=sha(a.domains),normalform_proof=proof,normalform_proof_sha256=sha(proof),pairs=proved,normalform_required=True,whole_test_node_closed=False),indent=2));out=dict(type='chiral_contact_tensor_pair_conflicts_numerical_v1',evidence='NUMERISCH, unter BEWIESENER Ecknormalform; rationale Stichprobe',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),pairs_tested=tested,new_conflicts=len(pairs),contact_pins=sum(p[0]>=0 for p in pins),graph=str(graph),graph_sha256=sha(graph),witnesses=str(npz),witnesses_sha256=sha(npz),sample_certificate=str(exactfile),sample_certificate_sha256=sha(exactfile),sample_pairs=len(proved),sample_failed=failed,screen_cpu=elapsed,cpu=time.process_time()-start,normalform_required=True,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
