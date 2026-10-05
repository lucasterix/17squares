"""Freier Ausschlusskasten aus geprüfter Folge notwendiger Normalformen."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import sha,T
NORMALFORMS={'axis_pair_normalform_v1':'axis_pair_normalform','upper_left_corner_normalform_v1':'upper_left_corner_normalform','right_wall_axis_normalform_v1':'right_wall_axis_normalform','monotone_wall_push_v1':'monotone_wall_push'}
NORMALFORMS['axis_pair_normalform_v2']='axis_pair_normalform'
NORMALFORMS['axis_pair_normalform_v3']='axis_pair_normalform'
NORMALFORMS['upper_left_corner_normalform_v2']='upper_left_corner_normalform'
NORMALFORMS['right_wall_axis_normalform_v2']='right_wall_axis_normalform'
NORMALFORMS['axis_pair_normalform_v4']='axis_pair_normalform'
NORMALFORMS['axis_pair_quadrant_normalform_v1']='axis_pair_quadrant_normalform'
NORMALFORMS['axis_pair_quadrant_normalform_v2']='axis_pair_quadrant_normalform'
NORMALFORMS['axis_pair_quadrant_normalform_v3']='axis_pair_quadrant_normalform'
NORMALFORMS['upper_left_corner_quadrant_normalform_v1']='upper_left_corner_quadrant_normalform'
NORMALFORMS['wall_angle_restriction_v1']='wall_angle_restriction'
NORMALFORMS['upper_left_corner_normalform_v3']='upper_left_corner_normalform'
NORMALFORMS['right_wall_axis_normalform_v3']='right_wall_axis_normalform'
def verify(path):
    from verify_geometry import verify as verify_body
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']=='normalform_poly_cover_v1' and Q(d['T'])==T
    n=d['n'];assert n>=1 and d['labels']==list(range(n)) and d['normalforms']
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    current_c,current_r=d['center'],d['radii']
    for rec in d['normalforms']:
        assert sha(rec['path'])==rec['sha256'];nf=json.loads(Path(rec['path']).read_text());assert nf['type'] in NORMALFORMS
        assert Q(nf['T'])==T and nf['labels']==d['labels'] and nf['center']==current_c and nf['radii']==current_r
        module=__import__(NORMALFORMS[nf['type']]);v=module.verify(rec['path']);assert v['certificate_sha256']==rec['sha256']
        current_c,current_r=nf['proof']['inner_center'],nf['proof']['inner_radii']
    p=d['polynomial_certificate'];assert sha(p)==d['polynomial_certificate_sha256'];b=json.loads(Path(p).read_text())
    assert b['type'] in ['geometric_local_poly_farkas_v1','rotated_poly_cover_v1'] and Q(b['T'])==T and b['n']==n and b['labels']==d['labels']
    assert not b.get('orders') and not b.get('wall_contacts') and not b.get('class_pose_cover') and not b.get('class_angle_caps')
    for c,r,bc,br in zip(current_c,current_r,b['center'],b['radii']):
        c,r,bc,br=map(Q,[c,r,bc,br]);assert br>=0 and bc-br<=c-r<=c+r<=bc+br
    v=verify_body(p);assert v['chart_closed'] and v['open_leaves']==0 and d['chart_closed'] and d['open_leaves']==0
    out=dict(status='PASS_EXACT_CLOSED_NORMALFORM_POLY_COVER',certificate_sha256=sha(path),n=n,normalforms=len(d['normalforms']),chart_closed=True,closed_leaves=v['closed_leaves'],open_leaves=0,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--normalform',action='append');ap.add_argument('--body');ap.add_argument('--tag');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    assert a.normalform and a.body and a.tag
    first=json.loads(Path(a.normalform[0]).read_text());b=json.loads(Path(a.body).read_text())
    d=dict(type='normalform_poly_cover_v1',T=str(T),n=len(first['labels']),labels=first['labels'],center=first['center'],radii=first['radii'],normalforms=[dict(path=p,sha256=sha(p)) for p in a.normalform],polynomial_certificate=a.body,polynomial_certificate_sha256=sha(a.body),chart_closed=True,open_leaves=0,full_test_node_closed=False,source=json.loads(Path(first['input']).read_text()).get('source',{}))
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(verify(p)))
if __name__=='__main__':main()
