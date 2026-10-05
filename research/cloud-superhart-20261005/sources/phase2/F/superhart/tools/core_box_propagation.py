"""Bewiesene Lagekontraktion durch neigungsabhängige Überschneidungsregionen."""
import argparse, hashlib, json, time
from fractions import Fraction as Q
from pathlib import Path
from tilt_core_cavity import T, boxes_from, cover

DEN=2**24
def down(x):return Q(x.numerator*DEN//x.denominator,DEN)
def up(x):return -down(-x)
def fresh_bounds(old,pieces):
    if not pieces:return None
    points=[p for piece in pieces for p in piece]
    return [[max(old[k][0],down(min(p[k] for p in points))),
             min(old[k][1],up(max(p[k] for p in points)))] for k in range(2)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def generate(source,tag,rounds=3):
    start=time.process_time();src=json.loads(Path(source).read_text());boxes=boxes_from(src);steps=[];closed=False
    for _ in range(rounds):
        changed=False
        order=sorted(range(len(boxes)),key=lambda j:sum(axis[1]-axis[0] for axis in boxes[j][:2]),reverse=True)
        for target in order:
            proof,pieces=cover(boxes,target,return_pieces=True)
            new=fresh_bounds(boxes[target],pieces)
            if new is None:
                steps.append(dict(target=target,proof=proof,new_bounds=None));closed=True;break
            if new!=boxes[target][:2]:
                steps.append(dict(target=target,proof=proof,new_bounds=[[str(x) for x in axis] for axis in new]))
                boxes[target][:2]=new;changed=True
        if closed or not changed:break
    d=dict(type='tilt_core_box_propagation_v1',T=str(T),n=len(boxes),labels=list(range(len(boxes))),
           center=src['center'],radii=src['radii'],steps=steps,
           remaining_boxes=None if closed else [[[str(x) for x in axis] for axis in box] for box in boxes],
           chart_closed=closed,open_leaves=0 if closed else 1,closed_leaves=1 if closed else 0,
           source=dict(path=str(source),sha256=sha(source)),cpu=time.process_time()-start,
           full_test_node_closed=False)
    if src.get('wall_contacts'):d['wall_contacts']=src['wall_contacts']
    p=Path('data',tag+'.json');p.write_text(json.dumps(d,indent=2));return p,verify(p)

def verify(path):
    start=time.process_time();raw=Path(path).read_bytes();d=json.loads(raw)
    assert d['type']=='tilt_core_box_propagation_v1' and Q(d['T'])==T
    assert d['labels']==list(range(d['n']))
    boxes=boxes_from(d);closed=False
    for index,step in enumerate(d['steps']):
        assert not closed
        target=step['target'];assert type(target) is int and 0<=target<len(boxes)
        proof,pieces=cover(boxes,target,Q(step['proof']['epsilon']),return_pieces=True)
        assert step['proof']==proof
        expected=fresh_bounds(boxes[target],pieces)
        actual=None if step['new_bounds'] is None else [[Q(x) for x in axis] for axis in step['new_bounds']]
        assert expected==actual
        if expected is None:closed=True;assert index==len(d['steps'])-1
        else:
            assert all(a<=b for a,b in expected)
            boxes[target][:2]=expected
    remaining=None if closed else [[[str(x) for x in axis] for axis in box] for box in boxes]
    assert d['remaining_boxes']==remaining and d['chart_closed']==closed and d['open_leaves']==(0 if closed else 1)
    out=dict(status='PASS_EXACT_'+('CLOSED' if closed else 'PARTIAL')+'_TILT_CORE_BOX_PROPAGATION',
             certificate_sha256=hashlib.sha256(raw).hexdigest(),n=d['n'],steps=len(d['steps']),
             chart_closed=closed,open_leaves=0 if closed else 1,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag');ap.add_argument('--rounds',type=int,default=3);ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.source)))
    else:
        assert a.tag and all(x.isalnum() or x in '_-' for x in a.tag) and 1<=a.rounds<=20
        p,r=generate(a.source,a.tag,a.rounds);print(json.dumps(dict(certificate=str(p),verification=r)))
