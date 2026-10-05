"""Notwendige Normalform durch gemeinsame achsenparallele Paarersetzung.

Die Ausgabe schließt die Ausgangsbox nicht; ihre Endpunktbox bleibt zu prüfen.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from poly_core import Jet,pair_rows
from axis_pair_constants import verify as verify_constants
from monotone_wall_push import boxes,height_upper
T=Q('4675530093604551/1000000000000000')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def possible(d,i,j):
    c=list(map(Q,d['center']));r=list(map(Q,d['radii']));allowed=[];excluded=[]
    for o in range(8):
        jets=[Jet(p,c,r) for p in pair_rows(i,j,o)]
        v=next((k for k,row in enumerate(jets) if row.upper(r)<0),None)
        if v is None:allowed.append(o)
        else:excluded.append(dict(option=o,vertex=v,upper=str(jets[v].upper(r))))
    return dict(pair=[i,j],allowed=allowed,excluded=excluded)
def universal(b,point):
    gaps=[];h=height_upper(b)+Q(1,2)
    for axis in [0,1]:
        gaps.extend([(b[axis][0]-point[axis]-h,axis,1),(point[axis]-b[axis][1]-h,axis,-1)])
    gap,axis,direction=max(gaps)
    if gap>=0:return dict(kind='universal_axis_separation',axis=axis,direction=direction,gap=str(gap))
def construct(d,A,C,positive_block=False,signed=False,wide=False):
    e=Q(17,100) if wide else Q(1,100);cymax=Q(4,5) if wide else Q(3,5);assert not wide or signed
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n))
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    assert type(A) is int and type(C) is int and 0<=C<A<n
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b)
    assert all((-e if signed else 0)<=b[i][2][0]<=b[i][2][1]<=e for i in [A,C])
    if signed:assert b[C][1][1]<=cymax
    ac=possible(d,C,A);assert ac['allowed'] and set(ac['allowed'])<=set([0,5]),'horizontale Paarordnung'
    records=[]
    for B in range(n):
        if B in [A,C]:continue
        rc=universal(b[B],[Q(1,2),Q(1,2)]);assert rc is not None,('Eckersetzung ohne universellen Abstand',B)
        ra=universal(b[B],[Q(3,2),Q(1,2)])
        if ra is None:
            normal='v'
            if positive_block and Q(1,4)<=b[B][2][0]<=b[B][2][1]<=Q(1,2):normal='u'
            else:assert -Q(1,2)<=b[B][2][0]<=b[B][2][1]<=(-Q(1,4) if signed else 0),'Blocknormalen-Kegel'
            i,j=sorted([A,B]);ab=possible(d,i,j);opt=(7 if B>A else 3) if normal=='v' else (5 if B>A else 1)
            assert ab['allowed']==[opt],('Einzige Trennachse muss -Normal_B sein',B,ab['allowed'])
            ra=dict(kind='support_dominance',normal_square=B,normal=normal,cone='wx>0,wx/2<=wy<=2wx' if signed else 'wx>=0,wy>=wx/2',pair_proof=ab)
        records.append(dict(square=B,corner=rc,wall_neighbor=ra))
    inner=[[[x for x in axis] for axis in v] for v in b]
    inner[C]=[[Q(1,2),Q(1,2)],[Q(1,2),Q(1,2)],[Q(0),Q(0)]]
    inner[A]=[[Q(3,2),Q(3,2)],[Q(1,2),Q(1,2)],[Q(0),Q(0)]]
    return dict(pair_proof=ac,replacement_corner=['1/2','1/2','0'],replacement_neighbor=['3/2','1/2','0'],pairs=records,
                inner_center=[str(sum(axis)/2) for v in inner for axis in v],inner_radii=[str((axis[1]-axis[0])/2) for v in inner for axis in v])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type'] in ['axis_pair_normalform_v1','axis_pair_normalform_v2','axis_pair_normalform_v3','axis_pair_normalform_v4'] and Q(d['T'])==T and T>=2
    assert sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text())
    assert src['labels']==d['labels'] and src['center']==d['center'] and src['radii']==d['radii']
    if d['type'] in ['axis_pair_normalform_v3','axis_pair_normalform_v4']:
        from signed_axis_pair_constants import verify as signed_verify
        v=signed_verify(d['constants'])
        cd=json.loads(Path(d['constants']).read_text());assert cd['type']==('signed_axis_pair_dominance_constants_v2' if d['type']=='axis_pair_normalform_v4' else 'signed_axis_pair_dominance_constants_v1')
    else:v=verify_constants(d['constants'])
    assert v['certificate_sha256']==d['constants_sha256']
    assert construct(src,d['neighbor'],d['corner'],d['type']!='axis_pair_normalform_v1',d['type'] in ['axis_pair_normalform_v3','axis_pair_normalform_v4'],d['type']=='axis_pair_normalform_v4')==d['proof']
    out=dict(status='PASS_EXACT_NECESSARY_AXIS_PAIR_NORMALFORM',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--neighbor',type=int);ap.add_argument('--corner',type=int);ap.add_argument('--tag');ap.add_argument('--constants');ap.add_argument('--positive-block-support',action='store_true');ap.add_argument('--signed-small-angles',action='store_true');ap.add_argument('--wide-angles',action='store_true');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    src=json.loads(Path(a.input).read_text());proof=construct(src,a.neighbor,a.corner,a.positive_block_support or a.signed_small_angles or a.wide_angles,a.signed_small_angles or a.wide_angles,a.wide_angles)
    constants=a.constants or ('data/wide_signed_axis_pair_dominance_constants.json' if a.wide_angles else 'data/signed_axis_pair_dominance_constants.json' if a.signed_small_angles else 'data/axis_pair_dominance_constants.json')
    d=dict(type='axis_pair_normalform_v4' if a.wide_angles else 'axis_pair_normalform_v3' if a.signed_small_angles else 'axis_pair_normalform_v2' if a.positive_block_support else 'axis_pair_normalform_v1',T=str(T),input=a.input,input_sha256=sha(a.input),constants=constants,constants_sha256=sha(constants),labels=src['labels'],center=src['center'],radii=src['radii'],neighbor=a.neighbor,corner=a.corner,proof=proof)
    path=Path('data',a.tag+'.json');path.write_text(json.dumps(d,indent=2)+'\n')
    inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(axis_pair_normalform=str(path),sha256=sha(path)))
    Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(path),verification=verify(path))))
if __name__=='__main__':main()
