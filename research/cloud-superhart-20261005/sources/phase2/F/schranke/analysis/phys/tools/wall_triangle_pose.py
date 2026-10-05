"""Neigungsabhängige Dreiquadrat-Wandverbote, rationale Geometrie.

Siehe WAND_DREIECK_ABSTAND_BEWEIS.md. Der Vorfilter ist NUMERISCH;
--exact bestätigt ausgewählte Verbote ausschließlich mit Fraction.
"""
import argparse, json, math, time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import numba as nb
from conditional_core_capacity import sha
from bernstein_pose_pairs import angular

T=F('4675530093604551/1000000000000000')
COMB=np.array([[math.comb(i,j) if j<=i else 0 for j in range(5)] for i in range(5)],float)
POLYS=np.array([[1,0,2,0,1],[0,2,0,-2,0],[0,0,4,0,0],[1,0,-2,0,1],[1,2,0,2,-1]],float)

def transformed(box, wall, reflect):
    x,y,u=box
    if wall==0: b=[x,y,u]
    elif wall==1: b=[y,[T-x[1],T-x[0]],u]
    elif wall==2: b=[[T-x[1],T-x[0]],[T-y[1],T-y[0]],u]
    else: b=[[T-y[1],T-y[0]],x,u]
    if reflect:b=[[T-b[0][1],T-b[0][0]],b[1],[-u[1],-u[0]]]
    return b

def bern4(p,lo,hi):
    q=[sum(F(int(p[i]))*math.comb(i,j)*lo**(i-j)*(hi-lo)**j for i in range(j,5)) for j in range(5)]
    return [sum(q[j]*F(math.comb(k,j),math.comb(4,j)) for j in range(k+1)) for k in range(5)]

def exact_forced(A,R,forced):
    records=[]
    for owner in range(2):
        a,b=(A,R) if owner==0 else (R,A);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);dx=[b[0][0]-a[0][1],b[0][1]-a[0][0]];dy=[b[1][0]-a[1][1],b[1][1]-a[1][0]]
        assert a[2][0]>=0 or a[2][1]<=0
        for edge in range(4):
            option=4*owner+edge
            if option==forced:continue
            sign=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sign*v for v in nx];ny=[sign*v for v in ny];x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=None
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1
                upper=max((x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*(sig*c[l]-tau*s[l])/2+ny[k]*(sig*s[l]+tau*c[l])/2 for k in range(3) for l in range(3))
                if best is None or upper<best[1]:best=(vertex,upper)
            if best[1]>=0:return None
            records.append(dict(option=option,vertex=best[0],upper=str(best[1])))
    return records

def exact_triangle(A,B,R,va,vb,box_lower=False):
    assert 0<=R[2][0]<=R[2][1]<F(1,2)
    assert all(lo<=hi for b in [A,B,R] for lo,hi in b)
    assert all(b[2][0]>=0 or b[2][1]<=0 for b in [A,B])
    D2,SC,S2,C2,DSC=[bern4(p,*R[2]) for p in POLYS.astype(int)]
    DA,CA,SA=angular(*A[2]);DB,CB,SB=angular(*B[2]);sa=-1 if A[2][1]<=0 else 1;sb=-1 if B[2][1]<=0 else 1
    sA=-1 if va//2==0 else 1;tA=-1 if va%2==0 else 1;sB=-1 if vb//2==0 else 1;tB=-1 if vb%2==0 else 1
    Y=R[1][1];span=B[0][1]-A[0][0];upper=None
    for k in range(5):
        for l in range(3):
            for m in range(3):
                if box_lower:
                    v=DA[l]*DB[m]*(Y*D2[k]+span*SC[k]-DSC[k]/2-A[1][0]*S2[k]-B[1][0]*C2[k])
                    v+=DB[m]*(((sA*SC[k]+tA*S2[k])*CA[l]+(-tA*SC[k]+sA*S2[k])*SA[l])/2)
                    v+=DA[l]*(((-sB*SC[k]+tB*C2[k])*CB[m]+(tB*SC[k]+sB*C2[k])*SB[m])/2)
                else:
                    v=DA[l]*DB[m]*(Y*D2[k]+span*SC[k]-DSC[k]/2)
                    v+=DB[m]*(((sA*SC[k]+(tA-1)*S2[k])*CA[l]+(-tA*SC[k]+(sA-sa)*S2[k])*SA[l])/2)
                    v+=DA[l]*(((-sB*SC[k]+(tB-1)*C2[k])*CB[m]+(tB*SC[k]+(sB-sb)*C2[k])*SB[m])/2)
                upper=v if upper is None else max(upper,v)
    return upper

@nb.njit(cache=True)
def numeric_allowed(A,R):
    mask=0
    for owner in range(2):
        a,b=(A,R) if owner==0 else (R,A);al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh]);dx=np.array([b[0,0]-a[0,1],b[0,1]-a[0,0]]);dy=np.array([b[1,0]-a[1,1],b[1,1]-a[1,0]])
        for edge in range(4):
            sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=1e100
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;upper=-1e100
                for k in range(3):
                    for l in range(3):
                        v=(x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*(sig*c[l]-tau*s[l])/2+ny[k]*(sig*s[l]+tau*c[l])/2;upper=max(upper,v)
                best=min(best,upper)
            if best>=-1e-9:mask|=1<<(4*owner+edge)
    return mask

@nb.njit(cache=True)
def numeric_bern4(lo,hi):
    result=np.zeros((5,5))
    for p in range(5):
        for k in range(5):
            for j in range(k+1):
                q=0.
                for i in range(j,5):q+=POLYS[p,i]*COMB[i,j]*lo**(i-j)*(hi-lo)**j
                result[p,k]+=q*COMB[k,j]/COMB[4,j]
    return result

@nb.njit(cache=True)
def numeric_triangle(A,B,R,polys,box_lower=False):
    al,ah=A[2];bl,bh=B[2];DA=np.array([1+al*al,1+al*ah,1+ah*ah]);CA=2-DA;SA=np.array([2*al,al+ah,2*ah]);DB=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);CB=2-DB;SB=np.array([2*bl,bl+bh,2*bh]);sa=-1 if ah<=0 else 1;sb=-1 if bh<=0 else 1
    # An den Bandmitten minimierende Vertices; jedes gewählte Paar ist gültig.
    # Weitere Vertexpaare wären lediglich eine stärkere Suchheuristik.
    rt=(R[2,0]+R[2,1])/2;at=(al+ah)/2;bt=(bl+bh)/2
    va=0 if rt>=at else 1;vb=2 if rt>=bt else 0
    sA=-1 if va//2==0 else 1;tA=-1 if va%2==0 else 1;sB=-1 if vb//2==0 else 1;tB=-1 if vb%2==0 else 1
    upper=-1e100;Y=R[1,1];span=B[0,1]-A[0,0]
    for k in range(5):
        D2,SC,S2,C2,DSC=polys[:,k]
        for l in range(3):
            for m in range(3):
                if box_lower:
                    v=DA[l]*DB[m]*(Y*D2+span*SC-DSC/2-A[1,0]*S2-B[1,0]*C2)
                    v+=DB[m]*(((sA*SC+tA*S2)*CA[l]+(-tA*SC+sA*S2)*SA[l])/2)
                    v+=DA[l]*(((-sB*SC+tB*C2)*CB[m]+(tB*SC+sB*C2)*SB[m])/2)
                else:
                    v=DA[l]*DB[m]*(Y*D2+span*SC-DSC/2)
                    v+=DB[m]*(((sA*SC+(tA-1)*S2)*CA[l]+(-tA*SC+(sA-sa)*S2)*SA[l])/2)
                    v+=DA[l]*(((-sB*SC+(tB-1)*C2)*CB[m]+(tB*SC+(sB-sb)*C2)*SB[m])/2)
                upper=max(upper,v)
    return upper,va,vb

@nb.njit(cache=True)
def screen(boxes,classes,live,G):
    result=[];tested=0;forced=0
    frame=[i for i in live if classes[i]<3 and boxes[i,1,1]<=.8000000001]
    for r in live:
        if classes[r]<3 or boxes[r,2,0]<-1e-12 or boxes[r,1,0]>1.85:continue
        aa=[];bb=[]
        for f in frame:
            if G[f,r]:continue
            dx=max(0.,boxes[r,0,0]-boxes[f,0,1],boxes[f,0,0]-boxes[r,0,1])
            dy=max(0.,boxes[r,1,0]-boxes[f,1,1],boxes[f,1,0]-boxes[r,1,1])
            if dx>1.6 or dy>1.6:continue
            allowed=numeric_allowed(boxes[f],boxes[r]);tested+=1
            if allowed==32:aa.append(f)
            elif allowed==128:bb.append(f)
        if not aa or not bb:continue
        polys=numeric_bern4(boxes[r,2,0],boxes[r,2,1])
        for a in aa:
            for b in bb:
                if a==b or G[a,b]:continue
                forced+=1
                upper,va,vb=numeric_triangle(boxes[a],boxes[b],boxes[r],polys)
                if upper< -1e-9:result.append((a,b,r,va,vb,upper))
    return result,tested,forced

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('--tag',required=True);p.add_argument('--exact',type=int,default=0);p.add_argument('--witness-only');p.add_argument('--verify');p.add_argument('--active-report');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']];cl=np.asarray(d['pose_classes'],np.int32)[:,0]
    if a.verify:
        cert=json.load(open(a.verify));assert cert['type']=='wall_triangle_pose_conflicts_exact_v1' and cert['domains_sha256']==sha(a.domains) and not cert['whole_test_node_closed']
        for rec in cert['triples']:
            aa,bb,rr=[transformed(raw[i],rec['wall'],rec['reflect']) for i in rec['poses']]
            assert exact_forced(aa,rr,5)==rec['forced_A'] and exact_forced(bb,rr,7)==rec['forced_B']
            up=exact_triangle(aa,bb,rr,*rec['vertices'],box_lower=rec.get('box_lower',False));assert up<0 and str(up)==rec['upper']
        out=dict(status='PASS_EXACT_WALL_TRIANGLE_CONFLICTS',certificate_sha256=sha(a.verify),triples=len(cert['triples']),cpu=time.process_time()-start,whole_test_node_closed=False)
        Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    G=np.load(a.graph)['graph'];inactive=set(d['empty_indices'])
    if a.active_report:inactive.update(json.load(open(a.active_report))['inactive_indices'])
    live=np.asarray([i for i in range(len(raw)) if i not in inactive],np.int32);allrecords=[];totals=[]
    if a.witness_only:
        chosen=json.load(open(a.witness_only))['selected'];assert len(chosen)==17;live=np.asarray(chosen,np.int32)
    for wall in range(4):
        for reflect in [False,True]:
            boxes=np.asarray([transformed(b,wall,reflect) for b in raw],float)
            records,tested,forced=screen(boxes,cl,live,G)
            for aa,bb,rr,va,vb,up in records:allrecords.append(dict(poses=[int(aa),int(bb),int(rr)],wall=wall,reflect=reflect,vertices=[int(va),int(vb)],numeric_upper=float(up)))
            totals.append(dict(wall=wall,reflect=reflect,pair_tests=tested,forced_triples=forced,conflicts=len(records),cpu=time.process_time()-start));print('SCREEN '+json.dumps(totals[-1]),flush=True)
    candidates=[];seen=set()
    for r in allrecords:
        key=tuple(sorted(r['poses']))
        if key not in seen:candidates.append(r);seen.add(key)
    num=dict(type='wall_triangle_pose_conflicts_numerical_v1',evidence='NUMERISCH',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),active_report=a.active_report,witness_only=a.witness_only,triples=candidates,new_conflicts=len(candidates),screen_stats=totals,cpu=time.process_time()-start,whole_test_node_closed=False)
    nf=Path('data',a.tag+'_num.json');nf.write_text(json.dumps(num,indent=2));print('RESULT '+json.dumps({k:v for k,v in num.items() if k!='triples'}),flush=True)
    if a.exact:
        exact=[];failed=[]
        for rec in candidates[:a.exact]:
            aa,bb,rr=[transformed(raw[i],rec['wall'],rec['reflect']) for i in rec['poses']];fa=exact_forced(aa,rr,5);fb=exact_forced(bb,rr,7);up=exact_triangle(aa,bb,rr,*rec['vertices'])
            if fa is None or fb is None or up>=0:failed.append(rec);continue
            exact.append(dict(poses=rec['poses'],wall=rec['wall'],reflect=rec['reflect'],vertices=rec['vertices'],forced_A=fa,forced_B=fb,upper=str(up)))
        cert=dict(type='wall_triangle_pose_conflicts_exact_v1',evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',domains=a.domains,domains_sha256=sha(a.domains),numerical_candidates=str(nf),numerical_candidates_sha256=sha(nf),triples=exact,failed_exact_checks=failed,cpu=time.process_time()-start,whole_test_node_closed=False)
        Path('data',a.tag+'_exact.json').write_text(json.dumps(cert,indent=2));print('EXACT '+json.dumps({k:v for k,v in cert.items() if k not in ['triples','failed_exact_checks']},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
