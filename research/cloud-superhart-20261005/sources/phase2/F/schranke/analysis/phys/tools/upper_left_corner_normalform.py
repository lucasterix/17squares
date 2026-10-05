"""Notwendige Eckersetzung mit Stützdominanz in südöstlichem Normalenkegel."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import possible,universal,sha,T
from monotone_wall_push import boxes
def construct(d,C,signed=False,wide=False):
    e=Q(17,100) if wide else Q(1,100);assert not wide or signed
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n))
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    assert type(C) is int and 0<=C<n
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b)
    assert (-e if signed else 0)<=b[C][2][0]<=b[C][2][1]<=e
    records=[]
    for B in range(n):
        if B==C:continue
        rec=universal(b[B],[Q(1,2),T-Q(1,2)])
        if rec is None:
            normal='u'
            if signed and Q(1,4)<=b[B][2][0]<=b[B][2][1]<=Q(1,2):normal='-v'
            else:assert -Q(1,2)<=b[B][2][0]<=b[B][2][1]<=(-Q(1,4) if signed else 0)
            i,j=sorted([C,B]);pair=possible(d,i,j);opt=(5 if B>C else 1) if normal=='u' else (6 if B>C else 2)
            assert pair['allowed']==[opt],('nur -Normal_B von B zur Ecke',B,pair['allowed'])
            rec=dict(kind='support_dominance',normal_square=B,normal=normal,cone='wx>0,-2wx<=wy<=-wx/2' if signed else 'wx>0,-2wx<=wy<=0',pair_proof=pair)
        records.append(dict(square=B,proof=rec))
    inner=[[[x for x in axis] for axis in v] for v in b];inner[C]=[[Q(1,2),Q(1,2)],[T-Q(1,2),T-Q(1,2)],[Q(0),Q(0)]]
    return dict(replacement=['1/2',str(T-Q(1,2)),'0'],pairs=records,inner_center=[str(sum(axis)/2) for v in inner for axis in v],inner_radii=[str((axis[1]-axis[0])/2) for v in inner for axis in v])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type'] in ['upper_left_corner_normalform_v1','upper_left_corner_normalform_v2','upper_left_corner_normalform_v3'] and Q(d['T'])==T and T>=1
    assert sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text())
    assert src['labels']==d['labels'] and src['center']==d['center'] and src['radii']==d['radii']
    assert construct(src,d['corner'],d['type'] in ['upper_left_corner_normalform_v2','upper_left_corner_normalform_v3'],d['type']=='upper_left_corner_normalform_v3')==d['proof']
    out=dict(status='PASS_EXACT_NECESSARY_UPPER_LEFT_CORNER_NORMALFORM',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--corner',type=int);ap.add_argument('--tag');ap.add_argument('--signed-small-angles',action='store_true');ap.add_argument('--wide-angles',action='store_true');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    src=json.loads(Path(a.input).read_text());proof=construct(src,a.corner,a.signed_small_angles or a.wide_angles,a.wide_angles)
    d=dict(type='upper_left_corner_normalform_v3' if a.wide_angles else 'upper_left_corner_normalform_v2' if a.signed_small_angles else 'upper_left_corner_normalform_v1',T=str(T),input=a.input,input_sha256=sha(a.input),labels=src['labels'],center=src['center'],radii=src['radii'],corner=a.corner,proof=proof)
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n')
    inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(upper_left_corner_normalform=str(p),sha256=sha(p)))
    Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),verification=verify(p))))
if __name__=='__main__':main()
