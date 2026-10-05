"""Exakte Kapazität 1 für eine Vereinigung rationaler orientierter Poseboxen."""
from fractions import Fraction as F
from pathlib import Path
import argparse,hashlib,json,time

SQLO=F(1414213,1000000);SQHI=F(1414214,1000000)
assert SQLO*SQLO<2<SQHI*SQHI
def f(t,a,b):return (a*(1-t*t)+2*b*t)/(1+t*t)
def vector_range(interval,a,b):
    lo,hi=interval;assert F(-1001,1000)<=lo<=hi<=F(1001,1000) and a in [-1,0,1] and b in [-1,0,1]
    values=[f(lo,a,b),f(hi,a,b)]
    if not a and b:
        for t in [-1,1]:
            if lo<=t<=hi:values.append(F(b*t))
    elif a and not b:
        if lo<=0<=hi:values.append(F(a))
    elif a and b:
        positive=a*b>0;cl,ch=(SQLO-1,SQHI-1) if positive else (1-SQHI,1-SQLO)
        if lo<=ch and cl<=hi:values.append(SQHI if a>0 else -SQHI)
    return min(values),max(values)
def support_lower(A,B):
    al,ah=A[2];bl,bh=B[2]
    assert 1+min(al*bl,al*bh,ah*bl,ah*bh)>0
    lo=(al-bh)/(1+al*bh);hi=(ah-bl)/(1+ah*bl)
    if any(lo<=k<=hi for k in [-1,0,1]):return F(1)
    omega=lambda w:abs((1-w*w)/(1+w*w))+abs(2*w/(1+w*w))
    return (1+min(omega(lo),omega(hi)))/2
def witness(A,B,M):
    delta=[(B[k][0]-A[k][1],B[k][1]-A[k][0]) for k in range(2)];H=support_lower(A,B);upper=[]
    for owner in [A,B]:
        for edge in range(4):
            vals=[]
            for col in range(2):
                # n=(cos,sin), (-cos,-sin), (-sin,cos), (sin,-cos).
                aa,bb=(M[0][col],M[1][col]) if edge<2 else (M[1][col],-M[0][col])
                if edge%2:aa,bb=-aa,-bb
                lr=vector_range(owner[2],aa,bb);vals.append(max(v*w for v in lr for w in delta[col]))
            upper.append(sum(vals,F(0)))
    return H,upper

def verify_geometry(d):
    assert d['type']=='pose_clique_union_capacity_v1' and d['capacity']==1 and d['whole_test_node_closed'] is False
    M=d['center_matrix'];assert M in [[[1,0],[0,1]],[[1,-1],[1,1]]]
    cells=[[[F(x) for x in axis] for axis in row] for row in d['cells']]
    assert cells and all(len(c)==3 and all(len(axis)==2 and axis[0]<=axis[1] for axis in c) for c in cells)
    seen=set();worst=None
    for record in d['pairs']:
        i,j=record['pair'];assert 0<=i<=j<len(cells) and (i,j) not in seen;seen.add((i,j))
        H,U=witness(cells[i],cells[j],M);assert str(H)==record['support_lower'] and list(map(str,U))==record['projection_upper']
        assert len(U)==8 and max(U)<H;gap=max(U)-H;worst=gap if worst is None else max(worst,gap)
    assert len(seen)==len(cells)*(len(cells)+1)//2
    return worst

def main():
    ap=argparse.ArgumentParser();ap.add_argument('candidate');ap.add_argument('--verify',action='store_true');a=ap.parse_args();start=time.process_time();p=Path(a.candidate)
    if a.verify:
        d=json.loads(p.read_text());gap=verify_geometry(d);out=dict(status='PASS_EXACT_POSE_UNION_CAPACITY',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),cells=len(d['cells']),pairs=len(d['pairs']),largest_projection_minus_support=str(gap),cpu=time.process_time()-start,whole_test_node_closed=False);p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    candidate=json.loads(p.read_text());M=candidate['center_matrix'];cells=[[[F(x) for x in axis] for axis in c['bounds']] for c in candidate['cells']];pairs=[];failed=[]
    for i in range(len(cells)):
        for j in range(i,len(cells)):
            H,U=witness(cells[i],cells[j],M)
            if max(U)>=H:failed.append([i,j]);continue
            pairs.append(dict(pair=[i,j],support_lower=str(H),projection_upper=list(map(str,U))))
    out=dict(type='pose_clique_union_capacity_v1',evidence='NUMERISCH; rationale Geometrie intern geprüft, unabhängiger Replay erforderlich',capacity=1,center_matrix=M,cells=[[[str(x) for x in axis] for axis in c] for c in cells],pairs=pairs,source_mass=candidate['source_mass'],candidate_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),whole_test_node_closed=False,cpu=time.process_time()-start)
    if failed:Path('data/pose_union_failed.json').write_text(json.dumps(dict(failed=failed,cpu=time.process_time()-start)));print(json.dumps(dict(failed_pairs=len(failed),sample=failed[:5],cpu=time.process_time()-start)));return
    dest=p.with_name(p.stem+'_capacity.json');dest.write_text(json.dumps(out,indent=2));verify_geometry(out);print(json.dumps(dict(certificate=str(dest),cells=len(cells),pairs=len(pairs),cpu=time.process_time()-start)))
if __name__=='__main__':main()
