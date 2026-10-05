"""NUMERISCHE Kettensichtung; rationale Acht-Richtungs-Zertifikate.
Beweis: PROJEKTIONSKETTEN_BEWEIS.md. Kein Ganzer-Knoten-Schluss.
"""
import argparse,json,time,math
from fractions import Fraction as F
from pathlib import Path
import numpy as np,numba as nb
from bernstein_pose_pairs import angular
from wall_triangle_pose import numeric_allowed
from conditional_core_capacity import sha

def project(b,k):
    if k<2:return b[k]
    if k==2:return [b[0][0]+b[1][0],b[0][1]+b[1][1]]
    return [b[0][0]-b[1][1],b[0][1]-b[1][0]]

def components(nx,ny,k):
    if k==0:return nx,ny
    if k==1:return ny,nx
    if k==2:return [(x+y)/2 for x,y in zip(nx,ny)],[(x-y)/2 for x,y in zip(nx,ny)]
    return [(x-y)/2 for x,y in zip(nx,ny)],[(x+y)/2 for x,y in zip(nx,ny)]

@nb.njit(cache=True)
def projected(b,k):
    if k<2:return b[k,0],b[k,1]
    if k==2:return b[0,0]+b[1,0],b[0,1]+b[1,1]
    return b[0,0]-b[1,1],b[0,1]-b[1,0]

@nb.njit(cache=True)
def scalar_bound(I,J,chart,mask):
    zl,zh=projected(I,chart);ql,qh=projected(J,chart);trivial=ql-zh
    wchart=1-chart if chart<2 else 5-chart
    wl,wh=projected(I,wchart);vl,vh=projected(J,wchart);wlo=vl-wh;whi=vh-wl;bound=1e100
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);al,ah=a[2];bl,bh=b[2];D=np.array([1+al*al,1+al*ah,1+ah*ah]);C=2-D;S=np.array([2*al,al+ah,2*ah]);d=np.array([1+bl*bl,1+bl*bh,1+bh*bh]);c=2-d;s=np.array([2*bl,bl+bh,2*bh])
        for edge in range(4):
            if not mask&(1<<(4*owner+edge)):continue
            sign=1 if edge%2==0 else -1;nx,ny=(sign*C,sign*S) if edge<2 else (-sign*S,sign*C);eff=1 if owner==0 else -1
            if chart==0:A,B=eff*nx,eff*ny
            elif chart==1:A,B=eff*ny,eff*nx
            elif chart==2:A,B=eff*(nx+ny)/2,eff*(nx-ny)/2
            else:A,B=eff*(nx-ny)/2,eff*(nx+ny)/2
            if np.min(A)<=1e-12:bound=min(bound,trivial);continue
            best=-1e100
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1;lower=1e100
                for k in range(3):
                    for l in range(3):
                        support=D[k]*d[l]/2-nx[k]*(sig*c[l]-tau*s[l])/2-ny[k]*(sig*s[l]+tau*c[l])/2
                        for w in [wlo,whi]:lower=min(lower,(support-B[k]*d[l]*w)/(A[k]*d[l]))
                best=max(best,lower)
            bound=min(bound,best)
    return bound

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
                a,b=(i,j) if reverse==0 else (j,i);m=mask if reverse==0 else ((mask&15)<<4)|(mask>>4)
                v=scalar_bound(boxes[a],boxes[b],chart,m);lo,hi=projected(boxes[a],chart);ql,qh=projected(boxes[b],chart)
                if v>ql-hi+1e-8:
                    bound=math.floor(v*1e9)/1e9;edges.append((b,a,-bound));meta.append((a,b,bound))
    return edges,meta

@nb.njit(cache=True)
def negative_cycle(edges,n):
    d=np.zeros(n);pred=np.full(n,-1,np.int32);changed=-1
    for step in range(n):
        changed=-1
        for k in range(len(edges)):
            i,j,c=edges[k];i=int(i);j=int(j)
            if d[j]>d[i]+c+1e-10:d[j]=d[i]+c;pred[j]=k;changed=j
        if changed<0:return np.empty(0,np.int32)
    for k in range(n):
        if pred[changed]<0:return np.empty(0,np.int32)
        changed=int(edges[pred[changed],0])
    result=[];cur=changed
    while True:
        idx=pred[cur]
        if idx<0:return np.empty(0,np.int32)
        result.append(idx);cur=int(edges[idx,0])
        if cur==changed:break
        if len(result)>n:return np.empty(0,np.int32)
    return np.asarray(result[::-1],np.int32)

def exact_edge(I,J,chart,bound):
    zl,zh=project(I,chart);ql,qh=project(J,chart)
    if bound<=ql-zh:return dict(kind='box',lower=str(ql-zh))
    wc=1-chart if chart<2 else 5-chart;wl,wh=project(I,wc);vl,vh=project(J,wc);endpoints=[vl-wh,vh-wl];records=[]
    for owner in range(2):
        a,b=(I,J) if owner==0 else (J,I);D,C,S=angular(*a[2]);d,c,s=angular(*b[2]);dx=[b[0][0]-a[0][1],b[0][1]-a[0][0]];dy=[b[1][0]-a[1][1],b[1][1]-a[1][0]]
        assert a[2][0]>=0 or a[2][1]<=0
        for edge in range(4):
            option=4*owner+edge;sign=1 if edge%2==0 else -1;nx,ny=(C,S) if edge<2 else ([-v for v in S],C);nx=[sign*v for v in nx];ny=[sign*v for v in ny];x=dx[int(nx[1]>=0)];y=dy[int(ny[1]>=0)];best=None
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1
                upper=max((x*nx[k]+y*ny[k]-D[k]/2)*d[l]+nx[k]*(sig*c[l]-tau*s[l])/2+ny[k]*(sig*s[l]+tau*c[l])/2 for k in range(3) for l in range(3))
                if best is None or upper<best[1]:best=(vertex,upper)
            if best[1]<0:records.append(dict(option=option,kind='rejected',vertex=best[0],upper=str(best[1])));continue
            eff=1 if owner==0 else -1;A,B=components([eff*v for v in nx],[eff*v for v in ny],chart)
            if min(A)<=0:return None
            best=None
            for vertex in range(4):
                sig=-1 if vertex//2==0 else 1;tau=-1 if vertex%2==0 else 1
                lower=min(D[k]*d[l]/2-nx[k]*(sig*c[l]-tau*s[l])/2-ny[k]*(sig*s[l]+tau*c[l])/2-bound*A[k]*d[l]-w*B[k]*d[l] for k in range(3) for l in range(3) for w in endpoints)
                if best is None or lower>best[1]:best=(vertex,lower)
            if best[1]<0:return None
            records.append(dict(option=option,kind='projection',vertex=best[0],minimum_residual=str(best[1]),minimum_A=str(min(A))))
    return dict(kind='eight_direction_projection',directions=records)

def try_chain(raw,selected):
    boxes=[raw[i] for i in selected];num=np.asarray(boxes,float)
    for chart in range(4):
        edges,meta=numeric_edges(num,chart);cycle=negative_cycle(np.asarray(edges,float),len(selected)+1)
        if not len(cycle):continue
        exact=[];cost=F(0);failed=False
        for idx in cycle:
            i,j,c=edges[idx];i=int(i);j=int(j);a,b,bound=meta[idx]
            if i==len(selected):hi=project(boxes[j],chart)[1];rec=dict(kind='upper',u=-1,v=selected[j],cost=str(hi))
            elif j==len(selected):lo=project(boxes[i],chart)[0];rec=dict(kind='lower',u=selected[i],v=-1,cost=str(-lo))
            else:
                q=F(round(bound*1e9),10**9);proof=exact_edge(boxes[a],boxes[b],chart,q)
                if proof is None:failed=True;break
                rec=dict(kind='pair',u=selected[b],v=selected[a],poses=[selected[a],selected[b]],scalar_lower=str(q),cost=str(-q),proof=proof)
            exact.append(rec);cost+=F(rec['cost'])
        if failed or cost>=0:continue
        assert all(exact[k]['v']==exact[(k+1)%len(exact)]['u'] for k in range(len(exact)))
        ids=sorted({i for rec in exact for i in [rec['u'],rec['v']] if i>=0})
        return dict(projection=chart,poses=ids,cycle=exact,total_cost=str(cost))
    return None

def verify_record(raw,rec):
    k=rec['projection'];assert type(k) is int and 0<=k<4;total=F(0);seen=set()
    assert rec['cycle']
    for pos,e in enumerate(rec['cycle']):
        assert all(type(i) is int and -1<=i<len(raw) for i in [e['u'],e['v']]) and e['u']!=e['v']
        for i in [e['u'],e['v']]:
            if i>=0:
                b=raw[i];assert len(b)==3 and all(len(a)==2 and a[0]<=a[1] for a in b)
                assert all(abs(u)<F(1,2) for u in b[2]) and (b[2][0]>=0 or b[2][1]<=0)
        assert e['v']==rec['cycle'][(pos+1)%len(rec['cycle'])]['u'];seen.update(i for i in [e['u'],e['v']] if i>=0)
        if e['kind']=='upper':assert e['u']==-1 and F(e['cost'])==project(raw[e['v']],k)[1]
        elif e['kind']=='lower':assert e['v']==-1 and F(e['cost'])==-project(raw[e['u']],k)[0]
        else:
            assert e['kind']=='pair' and e['poses']==[e['v'],e['u']] and e['u']>=0 and e['v']>=0;q=F(e['scalar_lower']);assert F(e['cost'])==-q and exact_edge(raw[e['v']],raw[e['u']],k,q)==e['proof']
        total+=F(e['cost'])
    assert sorted(seen)==rec['poses'] and total<0 and str(total)==rec['total_cost']

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--loop',action='append',default=[]);p.add_argument('--tag',required=True);p.add_argument('--verify');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']]
    if a.verify:
        q=json.load(open(a.verify));assert q['type']=='rational_projection_chain_collection_v1' and q['domains_sha256']==sha(a.domains) and q['whole_test_node_closed'] is False
        for r in q['chains']:verify_record(raw,r)
        out=dict(status='PASS_EXACT_LOCAL_PROJECTION_CHAINS',certificate_sha256=sha(a.verify),chains=len(q['chains']),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    chains=[];opened=[];tested=0
    for loop in a.loop:
        q=json.load(open(loop))
        for r in q['steps']:
            if 'selected' not in r:continue
            tested+=1;rec=try_chain(raw,r['selected'])
            if rec is None:opened.append(dict(loop=loop,step=r['step']))
            else:rec.update(source_loop=loop,source_step=r['step']);chains.append(rec)
    result=dict(type='rational_projection_chain_collection_v1',evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',domains=a.domains,domains_sha256=sha(a.domains),tested_windows=tested,chains=chains,open_windows=opened,closed_windows=len(chains),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps({k:v for k,v in result.items() if k not in ['chains','open_windows']}),flush=True)

if __name__=='__main__':main()
