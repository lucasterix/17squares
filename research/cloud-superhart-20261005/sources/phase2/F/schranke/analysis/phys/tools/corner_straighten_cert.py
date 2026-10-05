"""Rationaler Vollbereichstest: stark geneigte Eckquadrate begradigen.

Geometrische Herleitung steht in ECK_BEGRADIGUNG_BEWEIS.md.
Kein Knotenausschluss folgt allein aus diesem geometrischen Zertifikat.
"""
import argparse,json,time,hashlib
from pathlib import Path
from fractions import Fraction as F
from poly_core import add,mul,scale,constant as K,variable as V
from corner_band_cert import bernstein_upper
H=F(20711,50000)

def power(p,n):
    q=K(1)
    for _ in range(n):q=mul(q,p)
    return q

def substitute(p,values):
    q={}
    for key,v in p.items():
        t=K(v)
        for i,n in key:t=mul(t,power(values[i],n))
        q=add(q,t)
    return q

def polynomials(case):
    u,r=V(0),V(1);uu,rr=mul(u,u),mul(r,r)
    da,dr=add(K(1),uu),add(K(1),rr)
    C,S=add(K(1),scale(uu,-1)),scale(u,2)
    c,s=add(K(1),scale(rr,-1)),scale(r,2)
    A=mul(u,add(K(1),scale(u,-1)))
    P,X=add(K(1),r),add(K(1),scale(r,-1))
    Y,G=mul(r,P),mul(r,X);dd=mul(da,dr)
    if case=='negative':
        dot=add(mul(C,c),scale(mul(S,s),-1))
        cross=add(mul(S,c),mul(C,s))
        tops=[add(mul(C,Y),mul(S,P)),add(mul(C,P),mul(S,X))]
    else:
        dot=add(mul(C,c),mul(S,s))
        cross=add(mul(S,c),scale(mul(C,s),-1))
        if case=='positive_ge':cross=scale(cross,-1)
        else:assert case=='positive_le'
        tops=[add(mul(C,P),mul(S,Y)),add(mul(C,X),mul(S,P))]
    hn=scale(mul(add(dd,dot,cross),dd),F(1,2))
    projections=[mul(add(mul(t,da),scale(mul(mul(A,add(C,S)),dr),-1)),dr) for t in tops]
    hminus=add(mul(P,da),scale(mul(A,dr),-1))
    bminus=add(scale(dr,F(3,10)),scale(G,-1))
    projections += [mul(add(mul(C,hminus),mul(mul(S,bminus),da)),dr),mul(add(mul(S,hminus),mul(mul(C,bminus),da)),dr)]
    projections += [mul(mul(add(mul(P,da),scale(mul(A,add(c,s)),-1)),da),dr)]
    projections += [mul(add(mul(c,hminus),mul(mul(s,bminus),da)),da),mul(add(mul(s,hminus),mul(mul(c,bminus),da)),da)]
    gaps=[add(hn,scale(p,-1)) for p in projections]
    if case=='positive_le':values=[u,mul(u,r)]
    elif case=='positive_ge':values=[u,add(u,mul(add(K(H),scale(u,-1)),r))]
    else:values=[u,r]
    return [substitute(p,values) for p in gaps]

def generate(lo,max_nodes):
    assert 0<lo<H
    start=time.process_time();nodes={};roots=[];opened=closed=0
    for case in ['positive_le','positive_ge','negative']:
        rows=polynomials(case);box=[[lo,H],[F(0),H if case=='negative' else F(1)]]
        roots.append(dict(id=case,case=case,bounds=[[str(v) for v in b] for b in box]))
        def walk(name,box,depth=0):
            nonlocal opened,closed
            lower=[-bernstein_upper(scale(p,-1),box) for p in rows]
            if min(lower)>0:
                nodes[name]=dict(kind='closed',lower=list(map(str,lower)));closed+=1;return
            if len(nodes)>=max_nodes or depth>=25:
                nodes[name]=dict(kind='open',lower=list(map(str,lower)));opened+=1;return
            # Both coordinates are normalized to their root widths.
            dim=max(range(2),key=lambda i:(box[i][1]-box[i][0])/(H-lo if i==0 else H if case=='negative' else 1))
            cut=sum(box[dim])/2;left=[b[:] for b in box];right=[b[:] for b in box];left[dim][1]=cut;right[dim][0]=cut
            nodes[name]=dict(kind='split',dim=dim,cut=str(cut),children=[name+'.0',name+'.1']);walk(name+'.0',left,depth+1);walk(name+'.1',right,depth+1)
        walk(case,box)
    return dict(type='high_angle_corner_straightening_v1',lo=str(lo),hi=str(H),corner_center_upper='4/5',new_center=['1/2','1/2'],new_half_angle='0',roots=roots,nodes=nodes,closed_leaves=closed,open_leaves=opened,full_angle_range_proved=not opened,evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',cpu=time.process_time()-start,whole_test_node_closed=False)

def verify(path):
    assert json.loads(Path(path).read_bytes())['whole_test_node_closed'] is False,'local lemma is not a whole-node certificate'
    raw=Path(path).read_bytes();d=json.loads(raw);lo=F(d['lo']);assert d['type']=='high_angle_corner_straightening_v1' and F(d['hi'])==H and d['corner_center_upper']=='4/5' and d['new_center']==['1/2','1/2'] and d['new_half_angle']=='0' and 0<lo<H
    start=time.process_time();seen=set();closed=opened=0
    assert len(d['roots'])==3
    for root,case in zip(d['roots'],['positive_le','positive_ge','negative']):
        box=[[lo,H],[F(0),H if case=='negative' else F(1)]];assert root==dict(id=case,case=case,bounds=[[str(v) for v in b] for b in box]);rows=polynomials(case)
        def walk(name,box):
            nonlocal closed,opened
            assert name not in seen;seen.add(name);node=d['nodes'][name]
            if node['kind']=='split':
                k=node['dim'];q=F(node['cut']);assert k in [0,1] and box[k][0]<q<box[k][1] and node['children']==[name+'.0',name+'.1']
                a=[b[:] for b in box];b=[b[:] for b in box];a[k][1]=q;b[k][0]=q;walk(node['children'][0],a);walk(node['children'][1],b);return
            vals=[-bernstein_upper(scale(p,-1),box) for p in rows];assert list(map(str,vals))==node['lower']
            if node['kind']=='closed':assert min(vals)>0;closed+=1
            else:assert node['kind']=='open';opened+=1
        walk(case,box)
    assert seen==set(d['nodes']) and closed==d['closed_leaves'] and opened==d['open_leaves'] and d['full_angle_range_proved']==(not opened)
    out=dict(status='PASS_EXACT_HIGH_CORNER_STRAIGHTENING' if not opened else 'PASS_EXACT_PARTIAL_HIGH_CORNER_STRAIGHTENING',sha256=hashlib.sha256(raw).hexdigest(),closed_leaves=closed,open_leaves=opened,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--lo',default='9/50');ap.add_argument('--max-nodes',type=int,default=1000);ap.add_argument('--tag',default='corner_straighten_018');ap.add_argument('--verify');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)))
    else:
        d=generate(F(a.lo),a.max_nodes);p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2));print(json.dumps({k:v for k,v in d.items() if k not in ['nodes','roots']}));print(json.dumps(verify(p)))
