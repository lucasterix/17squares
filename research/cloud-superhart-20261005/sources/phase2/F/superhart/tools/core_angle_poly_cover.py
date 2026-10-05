"""Exakter Schluss aus geometrischer Winkelüberdeckung und einer Polynomkarte."""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from tilt_core_cavity import verify_angle,boxes_from,T
from verify_poly_chart import verify as verify_poly

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify(path):
    start=time.process_time();raw=Path(path).read_bytes();d=json.loads(raw);assert d['type']=='core_angle_poly_cover_v1' and Q(d['T'])==T and d['labels']==list(range(d['n']))
    parent=boxes_from(d)
    for key in ['angle_certificate','polynomial_certificate']:assert sha(d[key])==d[key+'_sha256']
    c=json.loads(Path(d['angle_certificate']).read_text());r=verify_angle(d['angle_certificate']);assert c['n']==d['n'] and boxes_from(c)==parent and r['remaining_bounds'] is not None
    remaining=[[axis[:] for axis in box] for box in parent];remaining[c['target']][2]=list(map(Q,r['remaining_bounds']))
    p=json.loads(Path(d['polynomial_certificate']).read_text());assert not p.get('class_pose_cover') and p['n']==d['n'] and p['labels']==d['labels'] and p.get('wall_contacts',[])==d.get('wall_contacts',[])
    inner=boxes_from(p);assert all(inner[i][k][0]<=remaining[i][k][0]<=remaining[i][k][1]<=inner[i][k][1] for i in range(d['n']) for k in range(3))
    pv=verify_poly(d['polynomial_certificate']);assert pv['chart_closed'] and pv['open_leaves']==0
    assert d['chart_closed'] and d['open_leaves']==0
    out=dict(status='PASS_EXACT_CLOSED_CORE_ANGLE_POLY_COVER',certificate_sha256=hashlib.sha256(raw).hexdigest(),n=d['n'],chart_closed=True,open_leaves=0,closed_leaves=pv['closed_leaves'],contact_restricted=bool(d.get('wall_contacts')),full_test_node_closed=False,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--angle');ap.add_argument('--poly');ap.add_argument('--tag');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)))
    else:
        assert a.angle and a.poly and a.tag and all(x.isalnum() or x in '_-' for x in a.tag)
        c=json.loads(Path(a.angle).read_text());p=json.loads(Path(a.poly).read_text());out={key:c[key] for key in ['T','n','labels','center','radii']};out.update(type='core_angle_poly_cover_v1',angle_certificate=a.angle,angle_certificate_sha256=sha(a.angle),polynomial_certificate=a.poly,polynomial_certificate_sha256=sha(a.poly),chart_closed=True,open_leaves=0,full_test_node_closed=False)
        if p.get('wall_contacts'):out['wall_contacts']=p['wall_contacts']
        path=Path('data',a.tag+'.json');path.write_text(json.dumps(out,indent=2));print(json.dumps(verify(path)))
