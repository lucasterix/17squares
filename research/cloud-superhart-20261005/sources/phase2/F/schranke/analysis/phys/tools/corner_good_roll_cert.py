"""Exakte Stützpolynome eines nur einseitig gültigen Eck-Rotationssatzes.
Voraussetzung: positive Eckneigung und Kontakt mit der linken Eckwand.
Die unzulässige Behauptung für beide Kontaktseiten wird nicht benutzt.
"""
import json,time,hashlib,argparse
from pathlib import Path
from fractions import Fraction as F
from poly_core import add,mul,scale,constant as K,variable as V
from corner_band_cert import bernstein_upper
from corner_straighten_cert import substitute
H=F(20711,50000);A=F(9,50);R0=F(44,125)

def angle_rows(case):
    u,r=V(0),V(1);uu,rr=mul(u,u),mul(r,r);du,dr=add(K(1),uu),add(K(1),rr)
    C,S=add(K(1),scale(uu,-1)),scale(u,2);c,s=add(K(1),scale(rr,-1)),scale(r,2)
    a=mul(u,add(K(1),scale(u,-1)));P,G=add(K(1),r),mul(r,add(K(1),scale(r,-1)));dd=mul(du,dr)
    if case=='negative':dot=add(mul(C,c),scale(mul(S,s),-1));cross=add(mul(S,c),mul(C,s))
    else:
        dot=add(mul(C,c),mul(S,s));cross=add(mul(S,c),scale(mul(C,s),-1))
        if case=='positive_ge':cross=scale(cross,-1)
        else:assert case=='positive_le'
    hn=scale(mul(add(dd,dot,cross),dd),F(1,2))
    hp=add(mul(P,du),scale(mul(a,dr),-1));ag=add(mul(a,dr),scale(mul(G,du),-1))
    projections=[mul(add(mul(C,hp),mul(S,ag)),dr)]
    if case!='negative':projections.append(mul(add(mul(c,hp),mul(s,ag)),du))
    values=[u,mul(u,r)] if case=='positive_le' else [u,add(u,mul(add(K(H),scale(u,-1)),r))] if case=='positive_ge' else [u,r]
    return [substitute(add(hn,scale(p,-1)),values) for p in projections]

def scalar_rows():
    r=V(0);rr=mul(r,r);d=add(K(1),rr);c,s=add(K(1),scale(rr,-1)),scale(r,2);P,G=add(K(1),r),mul(r,add(K(1),scale(r,-1)));b=add(scale(d,F(3,10)),scale(G,-1));dd=mul(d,d)
    return [add(scale(dd,F(19,20)),scale(add(mul(s,P),mul(c,b)),-1)),add(dd,scale(add(mul(c,P),mul(s,b)),-1)),add(scale(dd,F(3,4)),scale(add(mul(s,P),scale(mul(c,G),-1)),-1))]

def specifications():
    result=[]
    for case in ['positive_le','positive_ge','negative']:result.append((case,angle_rows(case),[[F(0),A],[F(0),H if case=='negative' else F(1)]]))
    for i,p in enumerate(scalar_rows()):result.append(('scalar'+str(i),[p],[[R0 if i==1 else F(0),H],[F(0),F(1)]]))
    return result

def generate():
    start=time.process_time();roots=[];nodes={};closed=opened=0
    for name,ps,box in specifications():
        roots.append(dict(id=name,bounds=[[str(v) for v in b] for b in box],rows=len(ps)))
        def walk(name,box,depth=0):
            nonlocal closed,opened
            lows=[-bernstein_upper(scale(p,-1),box) for p in ps]
            if min(lows)>=0:nodes[name]=dict(kind='closed',lower=list(map(str,lows)));closed+=1;return
            if len(nodes)>300 or depth>=20:nodes[name]=dict(kind='open',lower=list(map(str,lows)));opened+=1;return
            widths=[box[i][1]-box[i][0] for i in [0,1]];k=max([0,1],key=lambda i:widths[i]/(H if i==0 and name.startswith('scalar') else A if i==0 else H if name.startswith('negative') else 1))
            q=sum(box[k])/2;a=[b[:] for b in box];b=[b[:] for b in box];a[k][1]=q;b[k][0]=q;nodes[name]=dict(kind='split',dim=k,cut=str(q),children=[name+'.0',name+'.1']);walk(name+'.0',a,depth+1);walk(name+'.1',b,depth+1)
        walk(name,box)
    return dict(type='positive_left_contact_corner_axis_roll_v1',half_angle_max=str(A),other_half_angle_padding=str(H),negative_other_cut=str(R0),small_other_margin=str((1-R0*R0)*(1-A)-2*R0),sin_upper='7/20',alpha_upper='3/20',own_bad_normal_upper='59/80',roots=roots,nodes=nodes,closed_leaves=closed,open_leaves=opened,full_range_proved=not opened,cpu=time.process_time()-start,evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',whole_test_node_closed=False)

def verify(path):
    assert json.loads(Path(path).read_bytes())['whole_test_node_closed'] is False,'local lemma is not a whole-node certificate'
    raw=Path(path).read_bytes();d=json.loads(raw);assert d['type']=='positive_left_contact_corner_axis_roll_v1' and F(d['half_angle_max'])==A and F(d['other_half_angle_padding'])==H and F(d['negative_other_cut'])==R0
    assert F(d['small_other_margin'])==(1-R0*R0)*(1-A)-2*R0>0 and d['sin_upper']=='7/20' and d['alpha_upper']=='3/20' and d['own_bad_normal_upper']=='59/80'
    assert 7+7*A*A-40*A>0 and A-A*A<F(3,20) and F(7,20)*F(5,4)+F(3,10)==F(59,80)<1
    start=time.process_time();seen=set();closed=opened=0;spec=specifications();assert len(d['roots'])==len(spec)
    for root,(name,ps,box) in zip(d['roots'],spec):
        assert root==dict(id=name,bounds=[[str(v) for v in b] for b in box],rows=len(ps))
        def walk(name,box):
            nonlocal closed,opened
            assert name not in seen;seen.add(name);n=d['nodes'][name]
            if n['kind']=='split':
                k=n['dim'];q=F(n['cut']);assert k in [0,1] and box[k][0]<q<box[k][1] and n['children']==[name+'.0',name+'.1'];a=[b[:] for b in box];b=[b[:] for b in box];a[k][1]=q;b[k][0]=q;walk(n['children'][0],a);walk(n['children'][1],b);return
            lows=[-bernstein_upper(scale(p,-1),box) for p in ps];assert n['lower']==list(map(str,lows))
            if n['kind']=='closed':assert min(lows)>=0;closed+=1
            else:assert n['kind']=='open';opened+=1
        walk(name,box)
    assert seen==set(d['nodes']) and closed==d['closed_leaves'] and opened==d['open_leaves'] and d['full_range_proved']==(not opened)
    o=dict(status='PASS_EXACT_POSITIVE_LEFT_CORNER_ROLL' if not opened else 'PASS_EXACT_PARTIAL_POSITIVE_LEFT_CORNER_ROLL',sha256=hashlib.sha256(raw).hexdigest(),closed_leaves=closed,open_leaves=opened,cpu=time.process_time()-start,whole_test_node_closed=False);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(o,indent=2));return o

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--verify');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)))
    else:
        d=generate();p=Path('data/corner_good_roll.json');p.write_text(json.dumps(d,indent=2));print(json.dumps({k:v for k,v in d.items() if k not in ['roots','nodes']}));print(json.dumps(verify(p)))
