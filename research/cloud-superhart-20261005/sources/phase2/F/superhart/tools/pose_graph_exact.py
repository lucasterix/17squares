"""Rationaler Geometrie- und Graphreplay einer Posevereinigung mit Kapazität 2."""
from fractions import Fraction as F
from pathlib import Path
import argparse,hashlib,json,time
from pose_union_exact import witness

def independent_triple(n,edges):
    allbits=(1<<n)-1
    complement=[allbits^(1<<i) for i in range(n)]
    for i,j in edges:
        complement[i]&=~(1<<j);complement[j]&=~(1<<i)
    for i,bits in enumerate(complement):
        remaining=bits&~((1<<(i+1))-1)
        while remaining:
            bit=remaining&-remaining;j=bit.bit_length()-1;remaining^=bit
            common=bits&complement[j]
            if common:return i,j,(common&-common).bit_length()-1
    return None

def verify(d):
    assert d['type']=='pose_graph_union_capacity_v1' and d['capacity']==2 and d['whole_test_node_closed'] is False
    M=d['center_matrix'];assert M in [[[1,0],[0,1]],[[1,-1],[1,1]]]
    cells=[[[F(x) for x in axis] for axis in row] for row in d['cells']]
    assert cells and all(len(c)==3 and all(len(a)==2 and a[0]<=a[1] for a in c) for c in cells)
    seen=set();edges=[];worst=None
    for r in d['pairs']:
        i,j=r['pair'];assert isinstance(i,int) and isinstance(j,int) and 0<=i<=j<len(cells) and (i,j) not in seen;seen.add((i,j))
        H,U=witness(cells[i],cells[j],M)
        assert str(H)==r['support_lower'] and list(map(str,U))==r['projection_upper'] and max(U)<H
        gap=max(U)-H;worst=gap if worst is None else max(worst,gap)
        if i!=j:edges.append((i,j))
    assert all((i,i) in seen for i in range(len(cells)))
    assert independent_triple(len(cells),edges) is None
    return dict(cells=len(cells),edges=len(edges),self_pairs=len(cells),largest_projection_minus_support=str(worst))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('path');ap.add_argument('--verify',action='store_true');a=ap.parse_args();p=Path(a.path);start=time.process_time();d=json.loads(p.read_text())
    if a.verify:
        out=dict(status='PASS_EXACT_POSE_GRAPH_UNION_CAPACITY2',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**verify(d),cpu=time.process_time()-start,whole_test_node_closed=False)
        p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    assert d['float_capacity_at_most_two'];M=d['center_matrix'];cells=[[[F(x) for x in axis] for axis in row['bounds']] for row in d['cells']];pairs=[];edges=[];failed=[]
    for i,j in [(i,i) for i in range(len(cells))]+[tuple(e) for e in d['edges']]:
        H,U=witness(cells[i],cells[j],M)
        if max(U)>=H:failed.append([i,j]);continue
        pairs.append(dict(pair=[i,j],support_lower=str(H),projection_upper=list(map(str,U))))
        if i!=j:edges.append((i,j))
    triple=independent_triple(len(cells),edges)
    if any(i==j for i,j in failed) or triple is not None:
        out=dict(status='FAILED_EXACT_CAPACITY2',failed_pairs=failed,independent_triple=triple,cpu=time.process_time()-start);p.with_name(p.stem+'_failed.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    out=dict(type='pose_graph_union_capacity_v1',capacity=2,center_matrix=M,cells=[[[str(x) for x in a] for a in c] for c in cells],pairs=pairs,source_mass=d['source_mass'],candidate_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),whole_test_node_closed=False,cpu=time.process_time()-start)
    dest=p.with_name(p.stem+'_capacity.json');dest.write_text(json.dumps(out,indent=2));v=verify(out);print(json.dumps(dict(certificate=str(dest),**v,cpu=time.process_time()-start)))
if __name__=='__main__':main()
