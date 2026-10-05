"""Projektionsketten mit exakt gekoppeltem Winkel/Wandabstand.
Beweis: WANDHOEHEN_PROJEKTIONSKETTEN_BEWEIS.md.
"""
import json,argparse,time,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np,numba as nb
from projection_chain import negative_cycle
from rational_projection_basis import ZV,WV,project,wproject,projected,wprojected,components
from wall_triangle_pose import numeric_allowed
from bernstein_pose_pairs import angular
from conditional_core_capacity import sha
T=F('4675530093604551/1000000000000000');TF=float(T)
CH2=[1,2,1];CH4=[1,4,6,4,1]

def product2(a,b):
    return [sum(a[i]*b[k-i]*CH2[i]*CH2[k-i] for i in range(3) if 0<=k-i<3)/CH4[k] for k in range(5)]

@nb.njit(cache=True)
def prod2(a,b):
    z=np.zeros(5);p=np.array([1.,2.,1.]);q=np.array([1.,4.,6.,4.,1.])
    for i in range(3):
        for j in range(3):z[i+j]+=a[i]*b[j]*p[i]*p[j]/q[i+j]
    return z

def wall_bound(b,k,upper,mode):
    if mode==0:return wproject(b,k)[int(upper)],0
    r,s=map(int,WV[k]);weight=abs(r)+abs(s)
    return (T*(max(r,0)+max(s,0)),-weight) if upper else (T*(min(r,0)+min(s,0)),weight)

@nb.njit(cache=True)
def num_wall_bound(b,k,upper,mode):
    if mode==0:
        lo,hi=wprojected(b,k);return (hi if upper else lo),0
    r,s=WV[k];weight=abs(r)+abs(s)
    return (TF*(max(r,0)+max(s,0)),-weight) if upper else (TF*(min(r,0)+min(s,0)),weight)

@nb.njit(cache=True)
def wall_scalar(I,J,chart,mask):
    zl,zh=projected(I,chart);ql,qh=projected(J,chart);trivial=ql-zh;answer=1e100
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh]);ho=(C+(1 if al>=0 else -1)*S)/2;ha=(c+(1 if bl>=0 else -1)*s)/2;DD=prod2(D,D)
        for edge in range(4):
            option=4*owner+edge
            if not mask&(1<<option):continue
            sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);eff=1 if owner==0 else -1
            p,q=ZV[chart];r,ss=WV[chart];det=p*ss-q*r
            A=eff*(ss*nx-r*ny)/det;B=eff*(-q*nx+p*ny)/det
            if np.min(A)<=1e-12:answer=min(answer,trivial);continue
            if np.min(B)>=0:positive=True
            elif np.max(B)<=0:positive=False
            else:answer=min(answer,trivial);continue
            DA=prod2(D,A);DB=prod2(D,B);DnX=prod2(D,nx);DnY=prod2(D,ny);BHo=prod2(B,ho);best=-1e100
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=(sig*c-tau*s)/2;ry=(sig*s+tau*c)/2
                for mi in range(2):
                    for mj in range(2):
                        xi,ki=num_wall_bound(I,chart,not positive,mi);xj,kj=num_wall_bound(J,chart,positive,mj);lower=1e100
                        for k in range(5):
                            for l in range(3):
                                dyn=(kj*DB[k]*ha[l]-ki*BHo[k]*d[l]) if owner==0 else (kj*BHo[k]*d[l]-ki*DB[k]*ha[l])
                                numerator=DD[k]*d[l]/2-DnX[k]*rx[l]-DnY[k]*ry[l]-DB[k]*d[l]*(xj-xi)-dyn
                                lower=min(lower,numerator/(DA[k]*d[l]))
                        best=max(best,lower)
            answer=min(answer,best)
    return answer

def exact_wall_edge(I,J,chart,bound):
    records=[]
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);ho=[(x+(1 if a[2][0]>=0 else -1)*y)/2 for x,y in zip(C,S)];ha=[(x+(1 if b[2][0]>=0 else -1)*y)/2 for x,y in zip(c,s)];DD=product2(D,D)
        for edge in range(4):
            option=4*owner+edge;sg=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sg*v for v in nx];ny=[sg*v for v in ny];dx=[b[0][0]-a[0][1],b[0][1]-a[0][0]];dy=[b[1][0]-a[1][1],b[1][1]-a[1][0]];x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=None
            for v in range(4):
                sig=-1 if v//2==0 else 1;tau=-1 if v%2==0 else 1;up=max((x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*(sig*c[l]-tau*s[l])/2+ny[k]*(sig*s[l]+tau*c[l])/2 for k in range(3) for l in range(3))
                if best is None or up<best[1]:best=v,up
            if best[1]<0:records.append(dict(option=option,kind='rejected',vertex=best[0],upper=str(best[1])));continue
            eff=1 if owner==0 else -1;A,B=components([eff*v for v in nx],[eff*v for v in ny],chart)
            if min(A)<=0:return None
            if min(B)>=0:positive=True
            elif max(B)<=0:positive=False
            else:
                wi=wproject(I,chart);wj=wproject(J,chart);ends=[wj[0]-wi[1],wj[1]-wi[0]];best=None
                for vertex in range(4):
                    sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1
                    val=min(D[k]*d[l]/2-nx[k]*(sig*c[l]-tau*s[l])/2-ny[k]*(sig*s[l]+tau*c[l])/2-bound*A[k]*d[l]-w*B[k]*d[l] for k in range(3) for l in range(3) for w in ends)
                    if best is None or val>best[0]:best=val,vertex
                if best[0]<0:return None
                records.append(dict(option=option,kind='projection',vertex=best[1],minimum_A=str(min(A)),minimum_residual=str(best[0])));continue
            DA=product2(D,A);DB=product2(D,B);DnX=product2(D,nx);DnY=product2(D,ny);BHo=product2(B,ho);best=None
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;rx=[(sig*v-tau*w)/2 for v,w in zip(c,s)];ry=[(sig*w+tau*v)/2 for v,w in zip(c,s)]
                for mi in range(2):
                    for mj in range(2):
                        xi,ki=wall_bound(I,chart,not positive,mi);xj,kj=wall_bound(J,chart,positive,mj);res=[]
                        for k in range(5):
                            for l in range(3):
                                dyn=(kj*DB[k]*ha[l]-ki*BHo[k]*d[l]) if owner==0 else (kj*BHo[k]*d[l]-ki*DB[k]*ha[l])
                                res.append(DD[k]*d[l]/2-DnX[k]*rx[l]-DnY[k]*ry[l]-DB[k]*d[l]*(xj-xi)-dyn-bound*DA[k]*d[l])
                        val=min(res)
                        if best is None or val>best[0]:best=val,vertex,mi,mj
            if best[0]<0:return None
            records.append(dict(option=option,kind='wall_projection',vertex=best[1],bound_modes=[best[2],best[3]],positive_B=positive,minimum_A=str(min(A)),minimum_B=str(min(B)),maximum_B=str(max(B)),minimum_residual=str(best[0])))
    return dict(kind='eight_direction_rational_wall_projection',T=str(T),directions=records)

@nb.njit(cache=True)
def numeric_edges(boxes,chart):
    n=len(boxes);edges=[];meta=[]
    for i in range(n):
        lo,hi=projected(boxes[i],chart);edges.append((n,i,hi));meta.append((-1,i,0.));edges.append((i,n,-lo));meta.append((i,-1,0.))
    for i in range(n):
        for j in range(i+1,n):
            mask=numeric_allowed(boxes[i],boxes[j])
            if mask==0:continue
            for reverse in range(2):
                a,b=(i,j) if reverse==0 else (j,i);m=mask if reverse==0 else ((mask&15)<<4)|(mask>>4);v=wall_scalar(boxes[a],boxes[b],chart,m);lo,hi=projected(boxes[a],chart);ql,qh=projected(boxes[b],chart)
                if v>ql-hi+1e-7:
                    bound=math.floor((v-1e-8)*1e9)/1e9;edges.append((b,a,-bound));meta.append((a,b,bound))
    return edges,meta

def try_chain(raw,selected,charts=None):
    boxes=[raw[i] for i in selected];num=np.asarray(boxes,float)
    for chart in (range(len(ZV)) if charts is None else charts):
        edges,meta=numeric_edges(num,chart);cycle=negative_cycle(np.asarray(edges,float),len(selected)+1)
        if not len(cycle):continue
        exact=[];cost=F(0);failed=False
        for idx in cycle:
            i,j,c=edges[idx];i=int(i);j=int(j);a,b,bound=meta[idx]
            if i==len(selected):rec=dict(kind='upper',u=-1,v=selected[j],cost=str(project(boxes[j],chart)[1]))
            elif j==len(selected):rec=dict(kind='lower',u=selected[i],v=-1,cost=str(-project(boxes[i],chart)[0]))
            else:
                q=F(round(bound*1e9),10**9);proof=exact_wall_edge(boxes[a],boxes[b],chart,q)
                if proof is None:failed=True;break
                rec=dict(kind='pair',u=selected[b],v=selected[a],poses=[selected[a],selected[b]],scalar_lower=str(q),cost=str(-q),proof=proof)
            exact.append(rec);cost+=F(rec['cost'])
        if failed or cost>=0:continue
        assert all(exact[k]['v']==exact[(k+1)%len(exact)]['u'] for k in range(len(exact)))
        ids=sorted({i for e in exact for i in [e['u'],e['v']] if i>=0});return dict(projection=chart,poses=ids,cycle=exact,total_cost=str(cost))
    return None

def verify_record(raw,rec):
    k=rec['projection'];assert type(k) is int and 0<=k<len(ZV) and rec['cycle'];total=F(0);seen=set()
    for pos,e in enumerate(rec['cycle']):
        assert all(type(i) is int and -1<=i<len(raw) for i in [e['u'],e['v']]) and e['u']!=e['v'];assert e['v']==rec['cycle'][(pos+1)%len(rec['cycle'])]['u']
        for i in [e['u'],e['v']]:
            if i>=0:
                b=raw[i];assert len(b)==3 and all(len(a)==2 and a[0]<=a[1] for a in b) and all(abs(u)<F(1,2) for u in b[2]) and (b[2][0]>=0 or b[2][1]<=0);seen.add(i)
        if e['kind']=='upper':assert e['u']==-1 and F(e['cost'])==project(raw[e['v']],k)[1]
        elif e['kind']=='lower':assert e['v']==-1 and F(e['cost'])==-project(raw[e['u']],k)[0]
        else:
            assert e['kind']=='pair' and e['poses']==[e['v'],e['u']] and e['u']>=0 and e['v']>=0;q=F(e['scalar_lower']);assert F(e['cost'])==-q and exact_wall_edge(raw[e['v']],raw[e['u']],k,q)==e['proof']
        total+=F(e['cost'])
    assert sorted(seen)==rec['poses'] and total<0 and str(total)==rec['total_cost']

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--loops',nargs='*',default=[]);p.add_argument('--inputs',nargs='*',default=[]);p.add_argument('--tag',required=True);p.add_argument('--verify');p.add_argument('--limit',type=int,default=100);p.add_argument('--charts',default='all');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']]
    if a.verify:
        q=json.load(open(a.verify));assert q['type']=='rational_direction_projection_chain_collection_v1' and q['domains_sha256']==sha(a.domains) and q['whole_test_node_closed'] is False
        for rec in q['chains']:
            boxes=raw
            if 'source_input' in rec:
                assert rec['source_input_sha256']==sha(rec['source_input']);s=json.load(open(rec['source_input']));boxes=[[[F(s['center'][3*i+k])-F(s['radii'][3*i+k]),F(s['center'][3*i+k])+F(s['radii'][3*i+k])] for k in range(3)] for i in range(len(s['labels']))];assert [[[str(v) for v in axis] for axis in b] for b in boxes]==rec['input_outer_bounds']
            verify_record(boxes,rec)
        out=dict(status='PASS_EXACT_LOCAL_RATIONAL_DIRECTION_CHAINS',certificate_sha256=sha(a.verify),chains=len(q['chains']),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    chains=[];opened=[];tested=0
    for path in a.loops:
        source=json.load(open(path))
        for s in source['steps']:
            if 'selected' not in s:continue
            if tested>=a.limit:break
            tested+=1;q=try_chain(raw,s['selected'],None if a.charts=='all' else [int(k) for k in a.charts.split(',')])
            if q is None:opened.append(dict(loop=path,step=s['step']))
            else:q.update(source_loop=path,source_step=s['step']);chains.append(q)
    for path in a.inputs:
        source=json.load(open(path));boxes=[[[F(source['center'][3*i+k])-F(source['radii'][3*i+k]),F(source['center'][3*i+k])+F(source['radii'][3*i+k])] for k in range(3)] for i in range(len(source['labels']))];tested+=1;q=try_chain(boxes,list(range(len(boxes))),None if a.charts=='all' else [int(k) for k in a.charts.split(',')])
        if q is None:opened.append(dict(input=path))
        else:q.update(source_input=path,source_input_sha256=sha(path),input_outer_bounds=[[[str(v) for v in axis] for axis in b] for b in boxes]);chains.append(q)
    out=dict(type='rational_direction_projection_chain_collection_v1',domains=a.domains,domains_sha256=sha(a.domains),chains=chains,requested_charts=a.charts,tested=tested,closed=len(chains),opened=opened,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='chains'}),flush=True)

if __name__=='__main__':main()
