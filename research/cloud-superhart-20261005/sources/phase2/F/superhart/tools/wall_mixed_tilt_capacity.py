"""Bewiesene gewichtete Neigungskapazität; ausschließlich rationale Prüfung."""
import argparse,hashlib,itertools,json,time
from pathlib import Path
from fractions import Fraction as Q
T=Q('4675530093604551/1000000000000000')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def constants():
    low=Q(1,100);a=Q(2,5);b=Q(21,50);D=Q(4,5);h=Q(41,58);component=Q(21,29)
    assert a<=b<=Q(3,7) and 5*a-2>=0 and 7*b-3<=0
    assert 50*a*a-8>=0 and 58*b<=21*(1+a*a)
    rlo=(a-low)/(1+b*low);rhi=(b+low)/(1-b*low);assert Q(1,3)<=rlo<=rhi<=Q(1,2)
    gaps={'NN':1-2*low*(D-Q(1,2)),'NH':Q(6,5)-2*low*(D-Q(1,2)),'HH':1/component-(D-h)}
    assert Q(6,5)/component-(D-Q(1,2))>=gaps['NH']
    patterns=[]
    for word in itertools.product('NH',repeat=4):
        if word.count('H')<2:continue
        bound=sum(h if x=='H' else Q(1,2) for x in [word[0],word[-1]])+sum(gaps['HH' if word[i:i+2]==('H','H') else 'NN' if word[i:i+2]==('N','N') else 'NH'] for i in range(3))
        assert bound>T;patterns.append(dict(word=''.join(word),lower_side=str(bound),margin=str(bound-T)))
    assert Q(91,100)>Q(19,20)**2 and Q(24,5)>T and T<5
    return dict(type='wall_mixed_tilt_constants_v1',T=str(T),strip_depth=str(D),low_abs_t_max=str(low),high_abs_t_min=str(a),high_abs_t_max=str(b),high_half_height=str(h),high_normal_component=str(component),relative_abs_half_t=[str(rlo),str(rhi)],mixed_support='6/5',gap={k:str(v) for k,v in gaps.items()},four_type_patterns=patterns,max_selected_wall_count=4,score_low=2,score_high=3,score_cap=9)
def verify_constants(path):
    d=json.loads(Path(path).read_text());assert d==constants();return dict(status='PASS_EXACT_WALL_MIXED_TILT_CONSTANTS',certificate_sha256=sha(path),four_type_patterns=len(d['four_type_patterns']),score_cap=9)
def classify(t):
    lo,hi=t
    if -Q(1,100)<=lo<=hi<=Q(1,100):return 'N'
    if Q(2,5)<=lo<=hi<=Q(21,50) or -Q(21,50)<=lo<=hi<=-Q(2,5):return 'H'
    return None
def construct(d,wall):
    n=len(d['labels']);assert d['type']=='geometric_local_poly_input_v1' and d['labels']==list(range(n)) and len(d['center'])==len(d['radii'])==3*n and all(Q(x)>=0 for x in d['radii'])
    assert not d.get('orders') and not d.get('wall_contacts') and not d.get('class_angle_caps')
    assert wall in ['bottom','top','left','right'];axis=1 if wall in ['bottom','top'] else 0;records=[]
    for i in range(n):
        b=[[Q(c)-Q(r),Q(c)+Q(r)] for c,r in zip(d['center'][3*i:3*i+3],d['radii'][3*i:3*i+3])];kind=classify(b[2]);inside=b[axis][1]<=Q(4,5) if wall in ['bottom','left'] else b[axis][0]>=T-Q(4,5)
        if kind and inside:records.append(dict(square=i,kind=kind,score=2 if kind=='N' else 3))
    score=sum(r['score'] for r in records);assert score>9,('Gewichteter Wert überschreitet die bewiesene Kappe nicht',score)
    return dict(wall=wall,selected=records,score=score,cap=9)
def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());assert d['type']=='wall_mixed_tilt_capacity_v1' and Q(d['T'])==T and sha(d['input'])==d['input_sha256'];src=json.loads(Path(d['input']).read_text());assert d['n']==len(src['labels']) and d['labels']==src['labels'] and d['center']==src['center'] and d['radii']==src['radii'];v=verify_constants(d['constants']);assert v['certificate_sha256']==d['constants_sha256'];assert construct(src,d['proof']['wall'])==d['proof'];assert d['chart_closed'] and d['closed_leaves']==1 and d['open_leaves']==0
    out=dict(status='PASS_EXACT_CLOSED_WALL_MIXED_TILT_CAPACITY',certificate_sha256=sha(path),n=d['n'],chart_closed=True,closed_leaves=1,open_leaves=0,score=d['proof']['score'],cap=9,full_test_node_closed=False,cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--constants');ap.add_argument('--verify-constants');ap.add_argument('--verify');ap.add_argument('--input');ap.add_argument('--wall');ap.add_argument('--tag');a=ap.parse_args()
    if a.constants:Path(a.constants).write_text(json.dumps(constants(),indent=2)+'\n');print(json.dumps(verify_constants(a.constants)));return
    if a.verify_constants:print(json.dumps(verify_constants(a.verify_constants)));return
    if a.verify:print(json.dumps(verify(a.verify)));return
    d=json.loads(Path(a.input).read_text());proof=construct(d,a.wall);cp='data/wall_mixed_tilt_constants.json';out=dict(type='wall_mixed_tilt_capacity_v1',T=str(T),n=len(d['labels']),labels=d['labels'],center=d['center'],radii=d['radii'],input=a.input,input_sha256=sha(a.input),constants=cp,constants_sha256=sha(cp),proof=proof,chart_closed=True,closed_leaves=1,open_leaves=0,full_test_node_closed=False);p=Path('data',a.tag+'.json');p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(verify(p)))
if __name__=='__main__':main()
