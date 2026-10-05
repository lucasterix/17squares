"""Notwendige Einschränkung freier Rahmenwinkel durch Wandeinschluss."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import T,sha
from monotone_wall_push import boxes
TYPE='wall_angle_restriction_v1'
def construct(d,restrictions):
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n));assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps');assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii']);b=boxes(d);assert all(-Q(1,2)<=row[2][0]<=row[2][1]<=Q(1,2) for row in b);inner=[[[v for v in ax] for ax in row] for row in b];records=[];seen=set()
    for i,ee in restrictions:
        e=Q(ee);assert type(i) is int and 0<=i<n and i not in seen and 0<e<Q(1,2);seen.add(i);lo,hi=b[i][2];nl,nh=max(lo,-e),min(hi,e);assert nl<=nh,'Leere Winkelintervalle separat ausschliessen'
        rec=dict(square=i,bound=str(e),original_interval=[str(lo),str(hi)],restricted_interval=[str(nl),str(nh)])
        if lo < -e or hi>e:
            choices=[(b[i][0][1],0,'lower'),(T-b[i][0][0],0,'upper'),(b[i][1][1],1,'lower'),(T-b[i][1][0],1,'upper')];H,axis,side=min(choices);assert H>=0
            values=[1-2*H+2*t-(1+2*H)*t*t for t in [e,Q(1,2)]];assert min(values)>0,'Wandhoehe schraenkt Winkel nicht ausreichend ein'
            rec['wall_proof']=dict(axis=axis,side=side,height_upper=str(H),quadratic_coefficients=[str(1-2*H),'2',str(-1-2*H)],endpoint_values=[str(v) for v in values])
        inner[i][2]=[nl,nh];records.append(rec)
    return dict(restrictions=records,inner_center=[str(sum(ax)/2) for row in inner for ax in row],inner_radii=[str((ax[1]-ax[0])/2) for row in inner for ax in row])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']==TYPE and Q(d['T'])==T and sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text());assert all(src[k]==d[k] for k in ['labels','center','radii']);assert construct(src,d['restrictions'])==d['proof'];out=dict(status='PASS_EXACT_NECESSARY_WALL_ANGLE_RESTRICTION',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--restrict',nargs=2,action='append',metavar=('INDEX','BOUND'));ap.add_argument('--tag');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    d=json.loads(Path(a.input).read_text());restrictions=[[int(i),str(Q(e))] for i,e in a.restrict];proof=construct(d,restrictions);out=dict(type=TYPE,T=str(T),input=a.input,input_sha256=sha(a.input),labels=d['labels'],center=d['center'],radii=d['radii'],restrictions=restrictions,proof=proof);p=Path('data',a.tag+'.json');p.write_text(json.dumps(out,indent=2)+'\n');inner=dict(type='geometric_local_poly_input_v1',labels=d['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(wall_angle_restriction=str(p),sha256=sha(p)));Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),verification=verify(p))))
if __name__=='__main__':main()
