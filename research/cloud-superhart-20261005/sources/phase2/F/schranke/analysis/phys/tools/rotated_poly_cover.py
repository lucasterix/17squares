"""Freies physisches Fenster aus vollständig geschlossener gedrehter Karte."""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from rotation_chart_math import reconstruct
from verify_rotated_poly_chart import verify as verify_body
T=Q('4675530093604551/1000000000000000')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text())
    assert d['type']=='rotated_poly_cover_v1' and Q(d['T'])==T
    assert d['labels']==list(range(d['n'])) and not d.get('wall_contacts') and not d.get('class_pose_cover')
    assert sha(d['polynomial_certificate'])==d['polynomial_certificate_sha256']
    b=json.loads(Path(d['polynomial_certificate']).read_text());rec=b['coordinate_rotation']
    assert b['n']==d['n'] and b['labels']==d['labels'] and d['center']==rec['physical_center'] and d['radii']==rec['physical_radii']
    c,r=reconstruct(rec,d['n'],T);assert list(map(str,c))==b['center'] and list(map(str,r))==b['radii']
    v=verify_body(d['polynomial_certificate']);assert v['chart_closed'] and v['open_leaves']==0 and d['chart_closed'] and d['open_leaves']==0
    out=dict(status='PASS_EXACT_CLOSED_ROTATED_POLY_COVER',certificate_sha256=sha(path),n=d['n'],chart_closed=True,closed_leaves=v['closed_leaves'],open_leaves=0,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--body');ap.add_argument('--tag');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    assert a.body and a.tag
    b=json.loads(Path(a.body).read_text());rec=b['coordinate_rotation']
    d=dict(type='rotated_poly_cover_v1',T=b['T'],n=b['n'],labels=b['labels'],center=rec['physical_center'],radii=rec['physical_radii'],polynomial_certificate=a.body,polynomial_certificate_sha256=sha(a.body),chart_closed=True,open_leaves=0,full_test_node_closed=False,source=b['source'].get('physical_source',{}))
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(verify(p)))
if __name__=='__main__':main()
