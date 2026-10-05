"""Exakte notwendige Normalform: ein niedrig geneigtes Quadrat zur Bodenwand.

Der Kasten selbst ist hierdurch nicht geschlossen. Jeder hypothetischen
Packung im Ausgangskasten entspricht eine Packung im ausgewiesenen Innenkasten.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
from poly_core import Jet,pair_rows,add,scale,constant,variable,mul,shift,interval
T=Q('4675530093604551/1000000000000000')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def height_upper(b):return min(Q(1,2)+max(abs(b[2][0]),abs(b[2][1])),Q(71,100))
def boxes(d):return [[[Q(d['center'][3*i+k])-Q(d['radii'][3*i+k]),Q(d['center'][3*i+k])+Q(d['radii'][3*i+k])] for k in range(3)] for i in range(len(d['labels']))]
def derivative_lower(owner_band,phi_band,axis,sign):
    t,p=variable(0),variable(1);tt,pp=mul(t,t),mul(p,p)
    if axis==0:
        num=scale(mul(add(p,scale(t,-1)),add(constant(1),mul(t,p))),2)
    else:
        num=scale(add(mul(add(constant(1),scale(tt,-1)),add(constant(1),scale(pp,-1))),scale(mul(t,p),4)),-1)
    center=[sum(owner_band)/2,sum(phi_band)/2];radii=[(owner_band[1]-owner_band[0])/2,(phi_band[1]-phi_band[0])/2]
    return interval(shift(scale(num,sign),center),radii)[0]
def construct(d,A,C):
    n=len(d['labels']);assert d['labels']==list(range(n)) and not d.get('wall_contacts') and not d.get('orders')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    assert type(A) is int and type(C) is int and 0<=A<n and 0<=C<n and A!=C
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b)
    assert all(-Q(1,100)<=b[i][2][0]<=b[i][2][1]<=Q(1,100) for i in [A,C])
    e=max(abs(x) for i in [A,C] for x in b[i][2]);upper=Q(1,2)+max(abs(x) for x in b[A][2]);assert upper<T/2
    phi=[max(b[A][2][0],b[C][2][0]),max(b[A][2][1],b[C][2][1])]
    shiftbound=max(Q(0),b[A][1][1]-Q(1,2))*2*e/(1-e*e)
    tube=[list(v) for v in b[A]];tube[0]=[b[A][0][0]-shiftbound,b[A][0][1]+shiftbound];tube[1]=[Q(1,2),b[A][1][1]]
    assert tube[1][0]<=tube[1][1]
    assert tube[0][0]>=upper and tube[0][1]<=T-upper,'Behälterseiten nach Bewegung'
    c=list(map(Q,d['center']));r=list(map(Q,d['radii']));records=[]
    for B in range(n):
        if B==A:continue
        gaps=[]
        hsum=height_upper(tube)+height_upper(b[B])
        for axis in [0,1]:
            gaps.append((b[B][axis][0]-tube[axis][1]-hsum,axis,1))
            gaps.append((tube[axis][0]-b[B][axis][1]-hsum,axis,-1))
        gap,axis,direction=max(gaps)
        if gap>=0:
            records.append(dict(square=B,kind='universal_axis_separation',axis=axis,direction=direction,gap=str(gap)));continue
        i,j=sorted([A,B]);allowed=[];excluded=[];monotone=[]
        for option in range(8):
            js=[Jet(p,c,r) for p in pair_rows(i,j,option)]
            witness=next((k for k,row in enumerate(js) if row.upper(r)<0),None)
            if witness is not None:excluded.append(dict(option=option,vertex=witness,upper=str(js[witness].upper(r))));continue
            allowed.append(option);owner=i if option<4 else j;edge=option%4;axis=0 if edge<2 else 1;sgn=1 if edge%2==0 else -1
            moving_sign=-sgn if owner==A else sgn
            if B==C:
                assert axis==0 and moving_sign==1,'Begleiter muss über eine horizontale Achse getrennt sein'
                monotone.append(dict(option=option,kind='max_angle_sine_nonnegative'))
            else:
                low=derivative_lower(b[owner][2],phi,axis,moving_sign);assert low>=0,('Nicht monotone mögliche Achse',B,option,str(low))
                monotone.append(dict(option=option,kind='derivative_numerator_nonnegative',lower=str(low)))
        assert allowed,'Ausgangsbox mit unmöglichem Paar; keine Bewegungsannahme benötigt'
        records.append(dict(square=B,kind='all_possible_axes_monotone',pair=[i,j],allowed=allowed,excluded=excluded,monotone=monotone))
    inner=[[[x for x in axis] for axis in v] for v in b];inner[A][0]=tube[0];inner[A][1]=[Q(1,2),upper]
    return dict(shift_bound=str(shiftbound),phi_bounds=list(map(str,phi)),tube=[[str(x) for x in axis] for axis in tube],pairs=records,
                inner_center=[str(sum(axis)/2) for v in inner for axis in v],inner_radii=[str((axis[1]-axis[0])/2) for v in inner for axis in v])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']=='monotone_wall_push_v1' and Q(d['T'])==T
    assert sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text())
    assert src['type']=='geometric_local_poly_input_v1' and src['labels']==d['labels'] and src['center']==d['center'] and src['radii']==d['radii']
    expected=construct(src,d['target'],d['companion']);assert d['proof']==expected
    out=dict(status='PASS_EXACT_NECESSARY_WALL_PUSH',certificate_sha256=sha(path),n=len(d['labels']),target=d['target'],companion=d['companion'],chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--target',type=int);ap.add_argument('--companion',type=int);ap.add_argument('--tag');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    src=json.loads(Path(a.input).read_text());proof=construct(src,a.target,a.companion)
    d=dict(type='monotone_wall_push_v1',T=str(T),input=a.input,input_sha256=sha(a.input),labels=src['labels'],center=src['center'],radii=src['radii'],target=a.target,companion=a.companion,proof=proof)
    path=Path('data',a.tag+'.json');path.write_text(json.dumps(d,indent=2)+'\n')
    inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=src.get('source',{}))
    Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(path),verification=verify(path),inner='data/'+a.tag+'_inner_input.json')))
if __name__=='__main__':main()
