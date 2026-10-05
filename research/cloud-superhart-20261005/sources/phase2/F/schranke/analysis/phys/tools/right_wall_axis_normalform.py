"""Achsenersetzung an rechter Wand, Höhe bleibt erhalten."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import possible,sha,T
from monotone_wall_push import boxes,height_upper
E=Q(1,100);COS_MIN=(1-E*E)/(1+E*E)
def universal(b,new):
    h=height_upper(b)+Q(1,2);gaps=[]
    for k in [0,1]:gaps.extend([(b[k][0]-new[k][1]-h,k,1),(new[k][0]-b[k][1]-h,k,-1)])
    gap,axis,direction=max(gaps)
    if gap>=0:return dict(kind='universal_axis_separation',axis=axis,direction=direction,gap=str(gap))
def construct(d,A,signed=False,wide=False):
    e=Q(17,100) if wide else E;cm=(1-e*e)/(1+e*e);assert not wide or signed
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n))
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii']) and type(A) is int and 0<=A<n
    b=boxes(d);assert all(-Q(1,2)<=v[2][0]<=v[2][1]<=Q(1,2) for v in b)
    assert (-e if signed else 0)<=b[A][2][0]<=b[A][2][1]<=e and Q(1,2)<=b[A][1][0]<=b[A][1][1]<=T-Q(1,2)
    new=[[T-Q(1,2),T-Q(1,2)],b[A][1][:],[Q(0),Q(0)]];records=[]
    for B in range(n):
        if B==A:continue
        rec=universal(b[B],new)
        if rec is None:
            assert -Q(21,50)<=b[B][2][0]<=b[B][2][1]<=(-Q(1,3) if signed else 0)
            i,j=sorted([A,B]);pair=possible(d,i,j);horizontal=5 if A>B else 1;block_v=2 if B<A else 6
            assert pair['allowed'] and set(pair['allowed'])<=set([horizontal,block_v]),('nicht bewiesene Achse',B,pair['allowed'])
            dy=b[A][1][1]-b[B][1][0];slack=cm/2-Q(1,100)-dy
            if horizontal in pair['allowed']:assert slack>=0,('zu große Höhendifferenz',B,str(slack))
            rec=dict(kind='axis_or_support_dominance',normal_square=B,pair_proof=pair,horizontal_option=horizontal,block_v_option=block_v,dy_upper=str(dy),horizontal_slack=str(slack),angle_condition='t_B in [-21/50,0]')
            if signed:
                dylo=b[A][1][0]-b[B][1][1]
                if horizontal in pair['allowed']:assert dylo>=0
                rec.update(dy_lower=str(dylo),angle_condition='t_B in [-21/50,-1/3]')
        records.append(dict(square=B,proof=rec))
    inner=[[[x for x in axis] for axis in v] for v in b];inner[A]=new
    return dict(replacement_x=str(T-Q(1,2)),replacement_t='0',cosine_minimum=str(cm),pairs=records,inner_center=[str(sum(axis)/2) for v in inner for axis in v],inner_radii=[str((axis[1]-axis[0])/2) for v in inner for axis in v])
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type'] in ['right_wall_axis_normalform_v1','right_wall_axis_normalform_v2','right_wall_axis_normalform_v3'] and Q(d['T'])==T and T>=1
    assert sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text());assert all(src[k]==d[k] for k in ['labels','center','radii'])
    assert construct(src,d['square'],d['type'] in ['right_wall_axis_normalform_v2','right_wall_axis_normalform_v3'],d['type']=='right_wall_axis_normalform_v3')==d['proof']
    out=dict(status='PASS_EXACT_NECESSARY_RIGHT_WALL_AXIS_NORMALFORM',certificate_sha256=sha(path),n=len(d['labels']),chart_closed=False,full_test_node_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--square',type=int);ap.add_argument('--tag');ap.add_argument('--signed-small-angles',action='store_true');ap.add_argument('--wide-angles',action='store_true');ap.add_argument('--verify',action='store_true');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.input)));return
    src=json.loads(Path(a.input).read_text());proof=construct(src,a.square,a.signed_small_angles or a.wide_angles,a.wide_angles)
    d=dict(type='right_wall_axis_normalform_v3' if a.wide_angles else 'right_wall_axis_normalform_v2' if a.signed_small_angles else 'right_wall_axis_normalform_v1',T=str(T),input=a.input,input_sha256=sha(a.input),labels=src['labels'],center=src['center'],radii=src['radii'],square=a.square,proof=proof)
    p=Path('data',a.tag+'.json');p.write_text(json.dumps(d,indent=2)+'\n')
    inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],center=proof['inner_center'],radii=proof['inner_radii'],source=dict(right_wall_axis_normalform=str(p),sha256=sha(p)))
    Path('data',a.tag+'_inner_input.json').write_text(json.dumps(inner,indent=2)+'\n');print(json.dumps(dict(certificate=str(p),verification=verify(p))))
if __name__=='__main__':main()
