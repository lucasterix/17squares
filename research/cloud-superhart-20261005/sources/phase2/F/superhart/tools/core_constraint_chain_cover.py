"""Exact composition of necessary core angle/box restrictions and closure.

The original product is excluded only if every necessary transition is
reconstructed and the entire residual product has a fresh polynomial proof.
"""
import argparse,hashlib,json,time
from fractions import Fraction as Q
from pathlib import Path
from tilt_core_cavity import T,boxes_from,verify_angle
from core_box_propagation import verify as verify_boxes
from verify_poly_chart import verify as verify_poly

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify(path):
    start=time.process_time();raw=Path(path).read_bytes();d=json.loads(raw)
    assert d['type']=='core_constraint_chain_cover_v1' and Q(d['T'])==T
    assert d['labels']==list(range(d['n'])) and not d.get('wall_contacts') and not d.get('class_pose_cover')
    current=boxes_from(d);assert d['restrictions']
    for step in d['restrictions']:
        p=step['file'];assert sha(p)==step['sha256'];a=json.loads(Path(p).read_text())
        assert a['n']==d['n'] and a['labels']==d['labels'] and not a.get('wall_contacts')
        assert boxes_from(a)==current,'complete parent binding for each restriction'
        if a['type']=='tilt_core_angle_cover_v1':
            r=verify_angle(p);assert r['remaining_bounds'] is not None
            current[a['target']][2]=list(map(Q,r['remaining_bounds']))
        else:
            assert a['type']=='tilt_core_box_propagation_v1'
            r=verify_boxes(p);assert not r['chart_closed'] and a['remaining_boxes'] is not None
            current=[[[Q(x) for x in axis] for axis in box] for box in a['remaining_boxes']]
    p=d['polynomial_certificate'];assert sha(p)==d['polynomial_certificate_sha256']
    a=json.loads(Path(p).read_text());assert a['n']==d['n'] and a['labels']==d['labels']
    assert not a.get('wall_contacts') and not a.get('class_pose_cover')
    outer=boxes_from(a)
    assert all(outer[i][k][0]<=current[i][k][0]<=current[i][k][1]<=outer[i][k][1]
               for i in range(d['n']) for k in range(3)),'full residual containment'
    r=verify_poly(p);assert r['chart_closed'] and r['open_leaves']==0
    assert d['chart_closed'] and d['open_leaves']==0 and d['full_test_node_closed'] is False
    out=dict(status='PASS_EXACT_CLOSED_CORE_CONSTRAINT_CHAIN_COVER',
             certificate_sha256=hashlib.sha256(raw).hexdigest(),n=d['n'],
             chart_closed=True,open_leaves=0,closed_leaves=r['closed_leaves'],
             restrictions=len(d['restrictions']),contact_restricted=False,
             full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n')
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--restriction',action='append',default=[]);ap.add_argument('--poly');ap.add_argument('--tag');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    assert a.restriction and a.poly and a.tag and all(c.isalnum() or c in '_-' for c in a.tag)
    first=json.loads(Path(a.restriction[0]).read_text());d={k:first[k] for k in ['T','n','labels','center','radii']}
    d.update(type='core_constraint_chain_cover_v1',restrictions=[dict(file=p,sha256=sha(p)) for p in a.restriction],
             polynomial_certificate=a.poly,polynomial_certificate_sha256=sha(a.poly),
             chart_closed=True,open_leaves=0,full_test_node_closed=False)
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(verify(p)))

if __name__=='__main__':main()
