"""Notwendige Paarersetzung bei beliebigen Nordost-Trennnormalen."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import sha,T,possible,universal
from monotone_wall_push import boxes
from axis_pair_quadrant_constants import verify as constants_verify
TYPE='axis_pair_quadrant_normalform_v1'
def construct(d,A,C,large=False,vertical_escape=False):
    assert not vertical_escape or large
    e=Q(2,5) if large else Q(17,100)
    if large:from unit_projection_options import possible as options
    else:options=possible
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n))
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    assert type(A) is int and type(C) is int and 0<=C<A<n
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b)
    for k in [A,C]:assert -e<=b[k][2][0]<=b[k][2][1]<=e and b[k][1][1]<=Q(4,5),'Rahmenwinkel/Hoehenbereich'
    ac=options(d,C,A);assert ac['allowed'] and set(ac['allowed'])<=set([0,5]),'horizontale Paarordnung'
    records=[]
    for B in range(n):
        if B in [A,C]:continue
        rc=universal(b[B],[Q(1,2),Q(1,2)]);assert rc is not None,('Eckersetzung ohne universellen Abstand',B)
        ra=universal(b[B],[Q(3,2),Q(1,2)])
        if ra is None:
            i,j=sorted([A,B]);ab=options(d,i,j);directions=[]
            for opt in ab['allowed']:
                own=i if opt<4 else j;edge=opt%4;sigma=(1 if edge%2==0 else -1)*(1 if own==A else -1);dx=b[B][0][0]-b[A][0][1]
                if vertical_escape and edge>=2 and sigma==1 and b[own][2][1]>0 and dx>=Q(4,29):
                    directions.append(dict(option=opt,owner=own,normal='v',dx_lower=str(dx),dx_threshold='4/29',nonpositive_parameter_case='NE_support_dominance',nonnegative_parameter_case='B_bottom>=1'))
                elif large:
                    from direction_cone import prove as cone_prove
                    directions.append(cone_prove(d,i,j,opt,A,'NE'))
                else:
                    owner=i if opt<4 else j;edge=opt%4;direction=(1 if edge%2==0 else -1)*(1 if owner==A else -1)
                    assert direction==1,('Trennnormale ausserhalb Nordostquadrant',B,opt)
                    if edge<2:assert b[owner][2][0]>=0,('u-Normale braucht nichtnegative Neigung',owner,opt);normal='u'
                    else:assert b[owner][2][1]<=0,('v-Normale braucht nichtpositive Neigung',owner,opt);normal='v'
                    directions.append(dict(option=opt,owner=owner,normal=normal))
            ra=dict(kind='quadrant_or_vertical_separation' if vertical_escape else 'quadrant_support_dominance',cone='wx>=0,wy>=0',pair_proof=ab,directions=directions)
        records.append(dict(square=B,corner=rc,wall_neighbor=ra))
    inner=[[[x for x in axis] for axis in v] for v in b]
    inner[C]=[[Q(1,2),Q(1,2)],[Q(1,2),Q(1,2)],[Q(0),Q(0)]];inner[A]=[[Q(3,2),Q(3,2)],[Q(1,2),Q(1,2)],[Q(0),Q(0)]]
    return dict(pair_proof=ac,replacement_corner=['1/2','1/2','0'],replacement_neighbor=['3/2','1/2','0'],pairs=records,inner_center=[str(sum(axis)/2) for v in inner for axis in v],inner_radii=[str((axis[1]-axis[0])/2) for v in inner for axis in v])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type'] in [TYPE,'axis_pair_quadrant_normalform_v2','axis_pair_quadrant_normalform_v3'] and Q(d['T'])==T and T>=2
    assert sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text());assert all(src[k]==d[k] for k in ['labels','center','radii'])
    assert constants_verify(d['constants'])['certificate_sha256']==d['constants_sha256'];assert json.loads(Path(d['constants']).read_text())['type']==('axis_pair_quadrant_dominance_constants_v2' if d['type']!=TYPE else 'axis_pair_quadrant_dominance_constants_v1');
    if d['type']=='axis_pair_quadrant_normalform_v3':
        from mixed_vertical_escape_constants import verify as escape_verify
        assert escape_verify(d['escape_constants'])['certificate_sha256']==d['escape_constants_sha256']
    assert construct(src,d['neighbor'],d['corner'],d['type']!=TYPE,d['type']=='axis_pair_quadrant_normalform_v3')==d['proof']
    out=dict(status='PASS_EXACT_NECESSARY_AXIS_PAIR_QUADRANT_NORMALFORM',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--neighbor',type=int);ap.add_argument('--corner',type=int);ap.add_argument('--tag');ap.add_argument('--constants');ap.add_argument('--verify',action='store_true');ap.add_argument('--large-angles',action='store_true');ap.add_argument('--vertical-escape',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    a.large_angles=a.large_angles or a.vertical_escape;a.constants=a.constants or ('data/large_axis_pair_quadrant_dominance_constants.json' if a.large_angles else 'data/axis_pair_quadrant_dominance_constants.json');src=json.loads(Path(a.input).read_text());proof=construct(src,a.neighbor,a.corner,a.large_angles,a.vertical_escape);d=dict(type='axis_pair_quadrant_normalform_v3' if a.vertical_escape else 'axis_pair_quadrant_normalform_v2' if a.large_angles else TYPE,T=str(T),input=a.input,input_sha256=sha(a.input),constants=a.constants,constants_sha256=sha(a.constants),labels=src['labels'],center=src['center'],radii=src['radii'],neighbor=a.neighbor,corner=a.corner,proof=proof)
    if a.vertical_escape:d.update(escape_constants='data/mixed_vertical_escape_constants.json',escape_constants_sha256=sha('data/mixed_vertical_escape_constants.json'))
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n')
    inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(axis_pair_quadrant_normalform=str(p),sha256=sha(p)));Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),verification=verify(p))))
if __name__=='__main__':main()
