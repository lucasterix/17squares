"""Freies physisches Fenster exakt in gedrehte Koordinaten übertragen."""
import argparse,hashlib,json
from pathlib import Path
from fractions import Fraction as Q
from rotation_chart_math import reconstruct
T=Q('4675530093604551/1000000000000000')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);ap.add_argument('--p',default='2/5');a=ap.parse_args()
    d=json.loads(Path(a.input).read_text());assert d['type']=='geometric_local_poly_input_v1' and not d.get('wall_contacts') and not d.get('orders')
    n=len(d['labels']);quarters=[1 if Q(d['center'][3*i+2])+Q(d['radii'][3*i+2])<=-Q(1,4) else 0 for i in range(n)]
    rec=dict(type='rational_coordinate_rotation_v1',p=a.p,physical_center=d['center'],physical_radii=d['radii'],quarterturns=quarters)
    c,r=reconstruct(rec,n,T)
    out=dict(type='geometric_rotated_poly_input_v1',labels=d['labels'],center=list(map(str,c)),radii=list(map(str,r)),coordinate_rotation=rec,source=dict(path=a.input,sha256=hashlib.sha256(Path(a.input).read_bytes()).hexdigest(),physical_source=d.get('source',{})))
    path=Path('data',a.tag+'_input.json');path.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(path=str(path),n=n,quarterturns=quarters)))
if __name__=='__main__':main()
