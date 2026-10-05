"""Rationale positive Rahmenbeispiele; kein 17er-Packungszertifikat."""
from fractions import Fraction as Q
from pathlib import Path
import argparse, hashlib, itertools, json

T = Q('4675530093604551/1000000000000000')
PATH = Path('data/axis_frame_count_sharpness.json')

def frame(kind, counts):
    h = Q(1, 2)
    anchors = [(h,h), (T-h,h), (T-h,T-h), (h,T-h)]
    if kind == 'corner3_hugR1':
        anchors[1] = (T-1,h)
    poses = [dict(role=('hugR' if kind=='corner3_hugR1' and i==1 else 'corner'),
                  x=str(x), y=str(y), t='0') for i,(x,y) in enumerate(anchors)]
    for wall,n in enumerate(counts):
        for j in range(n):
            a = Q(3+2*j,2)
            x,y = [(a,h),(T-h,a),(a,T-h),(h,a)][wall]
            poses.append(dict(role='mid',wall=wall,x=str(x),y=str(y),t='0'))
    return dict(anchors=kind, counts=list(counts), poses=poses)

def verify(d):
    assert d['type']=='axis_frame_count_sharpness_examples_v1'
    assert d['T']==str(T) and d['whole_17_packing_claim'] is False
    expected = []
    for kind in ['corner4','corner3_hugR1']:
        for total in [5,6,7,8]:
            for v in itertools.product(range(3),repeat=4):
                if sum(v)==total: expected.append(frame(kind,v))
    assert d['examples']==expected and len(expected)==62
    for e in expected:
        seen=[0]*4
        for p in e['poses']:
            x,y=Q(p['x']),Q(p['y'])
            assert p['t']=='0' and Q(1,2)<=x<=T-Q(1,2) and Q(1,2)<=y<=T-Q(1,2)
            if p['role']=='mid':
                w=p['wall'];seen[w]+=1
                tang,normal=[(x,y),(y,T-x),(x,T-y),(y,x)][w]
                assert Q(6,5)<=tang<=T-Q(6,5) and normal<=Q(4,5)
            elif p['role']=='hugR':
                assert T-Q(6,5)<=x<=T-Q(4,5) and 0<=y<=Q(4,5)
            else:
                assert min(x,T-x)<=Q(4,5) and min(y,T-y)<=Q(4,5)
        assert seen==e['counts']
        for p,q in itertools.combinations(e['poses'],2):
            assert max(abs(Q(p['x'])-Q(q['x'])),abs(Q(p['y'])-Q(q['y'])))>=1
    return len(expected)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path,help='Vorhandene Beispiele frisch prüfen, ohne Dateien zu schreiben')
    args=parser.parse_args()
    if args.verify:
        d=json.loads(args.verify.read_text())
        n=verify(d)
        print(json.dumps(dict(status='PASS_EXACT_POSITIVE_FRAME_EXAMPLES',examples=n,
                              sha256=hashlib.sha256(args.verify.read_bytes()).hexdigest(),
                              whole_17_packing_claim=False)))
        raise SystemExit(0)
    examples=[]
    for kind in ['corner4','corner3_hugR1']:
        for total in [5,6,7,8]:
            for v in itertools.product(range(3),repeat=4):
                if sum(v)==total: examples.append(frame(kind,v))
    d=dict(type='axis_frame_count_sharpness_examples_v1',T=str(T),
           whole_17_packing_claim=False,examples=examples)
    n=verify(d)
    PATH.write_text(json.dumps(d,indent=2)+'\n')
    out=dict(status='PASS_EXACT_POSITIVE_FRAME_EXAMPLES',examples=n,
             sha256=hashlib.sha256(PATH.read_bytes()).hexdigest(),whole_17_packing_claim=False)
    PATH.with_name(PATH.stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))
