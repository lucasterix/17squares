"""Obere linke Ecke: Stützdominanz im ganzen Südostquadranten."""
import argparse,json,time
from fractions import Fraction as Q
from pathlib import Path
from axis_pair_normalform import universal,sha,T
from unit_projection_options import possible
from monotone_wall_push import boxes
TYPE='upper_left_corner_quadrant_normalform_v1'
def construct(d,C):
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n))
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii']) and type(C) is int and 0<=C<n
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b);records=[]
    for B in range(n):
        if B==C:continue
        rec=universal(b[B],[Q(1,2),T-Q(1,2)])
        if rec is None:
            i,j=sorted([C,B]);p=possible(d,i,j);directions=[]
            for opt in p['allowed']:
                from direction_cone import prove as cone_prove
                directions.append(cone_prove(d,i,j,opt,C,'SE'))
            rec=dict(kind='corner_quadrant_support_dominance',cone='wx>=0,wy<=0',pair_proof=p,directions=directions)
        records.append(dict(square=B,proof=rec))
    inner=[[[v for v in ax] for ax in box] for box in b];inner[C]=[[Q(1,2),Q(1,2)],[T-Q(1,2),T-Q(1,2)],[Q(0),Q(0)]]
    return dict(replacement=['1/2',str(T-Q(1,2)),'0'],pairs=records,inner_center=[str(sum(ax)/2) for box in inner for ax in box],inner_radii=[str((ax[1]-ax[0])/2) for box in inner for ax in box])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']==TYPE and Q(d['T'])==T and T>=1 and sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text());assert all(src[k]==d[k] for k in ['labels','center','radii']);assert construct(src,d['corner'])==d['proof']
    out=dict(status='PASS_EXACT_NECESSARY_UPPER_LEFT_CORNER_QUADRANT_NORMALFORM',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--corner',type=int);ap.add_argument('--tag');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    src=json.loads(Path(a.input).read_text());proof=construct(src,a.corner);d=dict(type=TYPE,T=str(T),input=a.input,input_sha256=sha(a.input),labels=src['labels'],center=src['center'],radii=src['radii'],corner=a.corner,proof=proof);p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n');inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(upper_left_corner_quadrant_normalform=str(p),sha256=sha(p)));Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),verification=verify(p))))
if __name__=='__main__':main()
