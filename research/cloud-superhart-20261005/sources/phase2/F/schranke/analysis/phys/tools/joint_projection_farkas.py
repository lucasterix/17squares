"""Gemeinsame x/y-Kopplung exakt bewiesener Paarprojektionen.

HiGHS sucht lediglich nichtnegative Multiplikatoren. Der Ausschluss entsteht
erst aus dem rationalen vollständigen Paarreplay und der strikten Restsumme.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,highspy
from scipy.sparse import csr_matrix
from rational_projection_basis import ZV,project
from rational_direction_chain import numeric_edges,exact_wall_edge
from conditional_core_capacity import sha

def make_rows(raw,selected):
    boxes=[raw[i] for i in selected];num=np.asarray(boxes,float);rows=[]
    for i,b in enumerate(boxes):
        for axis in [0,1]:
            rows.append(dict(kind='box',pose=selected[i],axis=axis,sign=1,lower=str(b[axis][0])))
            rows.append(dict(kind='box',pose=selected[i],axis=axis,sign=-1,lower=str(-b[axis][1])))
    for k in range(len(ZV)):
        edges,meta=numeric_edges(num,k)
        for (_,_,_), (i,j,bound) in zip(edges,meta):
            if i<0 or j<0:continue
            rows.append(dict(kind='pair',poses=[selected[i],selected[j]],projection=k,lower=str(F(round(bound*1e9),10**9))))
    return rows

def row_coeff(row,slots,n):
    a=np.zeros(2*n)
    if row['kind']=='box':a[2*slots[row['pose']]+row['axis']]=row['sign']
    else:
        i,j=[slots[v] for v in row['poses']];p,q=ZV[row['projection']];a[2*j:2*j+2]=[p,q];a[2*i:2*i+2]=[-p,-q]
    return a

def exact_margin(raw,rows):
    linear={};rhs=F(0)
    for r in rows:
        w=F(r['weight']);assert w>0;rhs+=w*F(r['lower'])
        if r['kind']=='box':
            key=r['pose'],r['axis'];linear[key]=linear.get(key,F(0))+w*r['sign']
        else:
            i,j=r['poses'];p,q=map(int,ZV[r['projection']])
            for axis,v in enumerate([p,q]):
                for idx,sg in [(i,-1),(j,1)]:key=idx,axis;linear[key]=linear.get(key,F(0))+w*sg*v
    maximum=sum(v*raw[i][axis][int(v>=0)] for (i,axis),v in linear.items());return rhs-maximum

def try_farkas(raw,selected):
    selected=sorted(set(selected));rows=make_rows(raw,selected);slots={i:k for k,i in enumerate(selected)};n=len(selected)
    for retry in range(5):
        A=csr_matrix(np.asarray([row_coeff(r,slots,n) for r in rows]));lp=highspy.HighsLp();lp.num_col_=2*n;lp.num_row_=len(rows);lp.col_cost_=np.zeros(2*n);lp.col_lower_=np.full(2*n,-highspy.kHighsInf);lp.col_upper_=np.full(2*n,highspy.kHighsInf);lp.row_lower_=np.asarray([float(F(r['lower'])) for r in rows]);lp.row_upper_=np.full(len(rows),highspy.kHighsInf);lp.a_matrix_.format_=highspy.MatrixFormat.kRowwise;lp.a_matrix_.start_=A.indptr;lp.a_matrix_.index_=A.indices;lp.a_matrix_.value_=A.data
        h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('presolve','off');h.passModel(lp);h.run()
        if h.getModelStatus()!=highspy.HighsModelStatus.kInfeasible:return None
        status,has,ray=h.getDualRay()
        if not has:return None
        v=np.asarray(ray,float)
        if np.max(v)<=1e-9:v=-v
        if np.min(v)<-1e-8 or np.max(v)<=0:return None
        v=v/np.max(v);chosen=[];failed=[]
        for index,value in enumerate(v):
            if value<=1e-12:continue
            w=F(float(value)).limit_denominator(10**9)
            if w<=0:continue
            rec=dict(rows[index],weight=str(w))
            if rec['kind']=='pair':
                i,j=rec['poses'];proof=exact_wall_edge(raw[i],raw[j],rec['projection'],F(rec['lower']))
                if proof is None:failed.append(index);continue
                rec['proof']=proof
            chosen.append(rec)
        if failed:rows=[r for k,r in enumerate(rows) if k not in failed];continue
        margin=exact_margin(raw,chosen)
        if margin<=0:return None
        used=sorted({i for r in chosen for i in ([r['pose']] if r['kind']=='box' else r['poses'])})
        return dict(poses=used,rows=chosen,contradiction_margin=str(margin),numeric_rows=len(rows),retries=retry)
    return None

def verify_record(raw,rec):
    assert rec['rows'];seen=set()
    for r in rec['rows']:
        assert F(r['weight'])>0
        if r['kind']=='box':
            i=r['pose'];axis=r['axis'];sign=r['sign'];assert type(i) is int and 0<=i<len(raw) and axis in [0,1] and sign in [-1,1];assert F(r['lower'])==sign*raw[i][axis][int(sign<0)];seen.add(i)
        else:
            assert r['kind']=='pair';i,j=r['poses'];k=r['projection'];assert all(type(v) is int and 0<=v<len(raw) for v in [i,j]) and i!=j and type(k) is int and 0<=k<len(ZV);assert exact_wall_edge(raw[i],raw[j],k,F(r['lower']))==r['proof'];seen.update([i,j])
        for i in seen:
            assert len(raw[i])==3 and all(len(a)==2 and a[0]<=a[1] for a in raw[i]);assert all(abs(t)<F(1,2) for t in raw[i][2]) and (raw[i][2][0]>=0 or raw[i][2][1]<=0)
    margin=exact_margin(raw,rec['rows']);assert margin>0 and str(margin)==rec['contradiction_margin'] and sorted(seen)==rec['poses']

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--loops',nargs='*',default=[]);p.add_argument('--inputs',nargs='*',default=[]);p.add_argument('--tag',required=True);p.add_argument('--verify');p.add_argument('--limit',type=int,default=100);a=p.parse_args();start=time.process_time();dom=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']]
    if a.verify:
        d=json.load(open(a.verify));assert d['type']=='joint_rational_projection_farkas_collection_v1' and d['whole_test_node_closed'] is False and d['domains_sha256']==sha(a.domains)
        for r in d['cards']:verify_record(raw,r)
        out=dict(status='PASS_EXACT_LOCAL_JOINT_PROJECTION_FARKAS',certificate_sha256=sha(a.verify),cards=len(d['cards']),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    cards=[];opened=[];tested=0
    for path in a.loops:
        d=json.load(open(path))
        for s in d['steps']:
            if 'selected' not in s or tested>=a.limit:continue
            tested+=1;r=try_farkas(raw,s['selected'])
            if r is None:opened.append(dict(loop=path,step=s['step']))
            else:verify_record(raw,r);r.update(source_loop=path,source_loop_sha256=sha(path),source_step=s['step']);cards.append(r)
            print('STEP '+json.dumps(dict(tested=tested,closed=len(cards),cpu=time.process_time()-start)),flush=True)
    out=dict(type='joint_rational_projection_farkas_collection_v1',domains=a.domains,domains_sha256=sha(a.domains),tested=tested,closed=len(cards),opened=opened,cards=cards,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='cards'}),flush=True)

if __name__=='__main__':main()
