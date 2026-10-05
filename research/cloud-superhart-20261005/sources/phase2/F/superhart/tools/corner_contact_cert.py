"""Exakte Konstanten des analytischen Kontakt-Normalformsatzes.
Die fünf Facettrechnungen werden in ECK_WANDKONTAKT_BEWEIS.md hergeleitet.
"""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,argparse

def produce():
    parent=Path('data/corner_straighten_018.json');sha=hashlib.sha256(parent.read_bytes()).hexdigest()
    pd=json.loads(parent.read_text());assert F(pd['lo'])==F(9,50) and F(pd['hi'])==F(20711,50000) and pd['whole_test_node_closed'] is False
    for kind in ['python','js']:
        d=json.loads(parent.with_name(parent.stem+'_'+kind+'_verify.json').read_text());assert d['status']=='PASS_EXACT_HIGH_CORNER_STRAIGHTENING' and d['sha256']==sha
    a=F(9,50);margin=1-4*a-3*a*a;assert margin>0
    D=F(4,5);coslower=F(7,10);difflower=F(1,2);hlo=F(1,2)
    assert F(1,2)-coslower**2>0
    bad=[D-coslower-difflower/2,D-2*hlo-difflower/2,D-coslower-difflower/2,D-coslower-hlo,D-coslower-hlo]
    assert max(bad)<0
    return dict(type='corner_wall_contact_normalform_constants_v1',high_angle_certificate=str(parent),high_angle_sha256=sha,low_half_angle_upper=str(a),cos_minus_sin_lower=str(difflower),cos_minus_sin_numerator_margin=str(margin),other_cos_lower=str(coslower),other_cos_square_margin=str(F(1,2)-coslower**2),half_width_lower=str(hlo),corner_center_upper=str(D),bad_mixed_face_coordinate_upper_margins=list(map(str,bad)),negative_quadrant_projection_upper='9/20',support_lower='1',whole_test_node_closed=False)

def verify(path):
    p=Path(path);d=json.loads(p.read_text());assert d==produce(),'saved constants differ from exact reconstruction'
    o=dict(status='PASS_EXACT_CORNER_CONTACT_CONSTANTS',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),whole_test_node_closed=False);p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(o,indent=2));return o

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--verify');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)))
    else:
        p=Path('data/corner_contact_constants.json');d=produce();p.write_text(json.dumps(d,indent=2));print(json.dumps(verify(p)))
