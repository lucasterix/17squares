"""Rationale Klassen-/Kachelschnitt-Überdeckung, ohne Referenzannahme."""
import argparse,json,pickle,hashlib,time
from pathlib import Path
from fractions import Fraction as F
T=F('4675530093604551/1000000000000000');H=F(20711,50000)
IMAGES=[([[1,0],[0,1]],[0,0],1),([[-1,0],[0,1]],[1,0],-1),([[1,0],[0,-1]],[0,1],-1),([[-1,0],[0,-1]],[1,1],1),([[0,1],[1,0]],[0,0],-1),([[0,-1],[1,0]],[1,0],1),([[0,1],[-1,0]],[0,1],1),([[0,-1],[-1,0]],[1,1],-1)]
def intersections(cl,box):
    cb=list(map(F,cl['box']));out=[]
    for image,(matrix,bias,sg) in enumerate(IMAGES):
        imagebox=[]
        for axis in range(2):
            values=[F(bias[axis])*T+matrix[axis][0]*x+matrix[axis][1]*y for x in cb[:2] for y in cb[2:]];imagebox.append([min(values),max(values)])
        imagebox.append([F(0),H] if sg==1 else [-H,F(0)])
        cut=[[max(a[0],b[0]),min(a[1],b[1])] for a,b in zip(box,imagebox)]
        if all(a<=b for a,b in cut):out.append(dict(image=image,bounds=[[str(x) for x in axis] for axis in cut]))
    if not out:return out,None
    outer=[[min(F(p['bounds'][axis][0]) for p in out),max(F(p['bounds'][axis][1]) for p in out)] for axis in range(3)]
    return out,outer
def outer_bounds(d):
    assert d['type']=='class_pose_tile_outer_cover_v1' and F(d['T'])==T and F(d['half_angle_padding'])==H;classes=d['classes'];assert all(c['signs']==[1] and c['k0']==0 and c['k1']==2486 for c in classes)
    count=[0]*len(classes);seen=set()
    for rec in d['slots']:
        label=rec['label'];ci=rec['class'];assert type(label) is int and label==len(seen) and type(ci) is int and 0<=ci<len(classes);seen.add(label);count[ci]+=1;box=[[F(x) for x in axis] for axis in rec['tile_bounds']];assert len(box)==3 and all(len(a)==2 and a[0]<=a[1] for a in box);parts,outer=intersections(classes[ci],box);assert parts==rec['intersections'] and outer is not None;assert [[str(x) for x in axis] for axis in outer]==rec['outer_bounds']
    assert count==[c['n'] for c in classes] and len(seen)==17
    return [[F(x) for x in axis] for rec in d['slots'] for axis in rec['outer_bounds']]
def verify(path,chart=None):
    p=Path(path);d=json.loads(p.read_text());bounds=outer_bounds(d);out=dict(status='PASS_EXACT_CLASS_POSE_OUTER_COVER',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),slots=len(d['slots']),whole_test_node_closed=False)
    if chart:
        q=Path(chart);cd=json.loads(q.read_text());assert cd['labels']==list(range(17)) and cd['source']['class_cover_sha256']==out['sha256'];center=[];radii=[]
        for rec in d['slots']:
            for lo,hi in rec['outer_bounds']:
                lo,hi=F(lo),F(hi);center.append(str((lo+hi)/2));radii.append(str((hi-lo)/2))
        assert cd['center']==center and cd['radii']==radii;out.update(chart_sha256=hashlib.sha256(q.read_bytes()).hexdigest(),status='PASS_EXACT_CLASS_POSE_CHART_COMPOSITION')
    p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('guide');ap.add_argument('input');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();sp=Path(a.state);st=pickle.load(open(sp,'rb'));guide=json.loads(Path(a.guide).read_text());inp=json.loads(Path(a.input).read_text());assert inp['labels']==list(range(17)) and len(guide['selected_assignment'])==17;classes=st['classes'];slots=[];center=[];radii=[]
    for label,(ci,*_) in enumerate(guide['selected_assignment']):
        c=list(map(F,inp['center'][3*label:3*label+3]));r=list(map(F,inp['radii'][3*label:3*label+3]));box=[[x-y,x+y] for x,y in zip(c,r)];parts,outer=intersections(classes[ci],box);assert outer is not None,(label,ci);slots.append(dict(label=label,class_=ci,tile_bounds=[[str(x) for x in axis] for axis in box],intersections=parts,outer_bounds=[[str(x) for x in axis] for axis in outer]));slots[-1]['class']=slots[-1].pop('class_');center.extend([(a+b)/2 for a,b in outer]);radii.extend([(b-a)/2 for a,b in outer])
    d=dict(type='class_pose_tile_outer_cover_v1',T=str(T),half_angle_padding=str(H),classes=classes,slots=slots,source_state=str(sp),source_state_sha256=hashlib.sha256(sp.read_bytes()).hexdigest(),source_guide_sha256=hashlib.sha256(Path(a.guide).read_bytes()).hexdigest(),source_input_sha256=hashlib.sha256(Path(a.input).read_bytes()).hexdigest(),whole_test_node_closed=False);dest=Path('data',a.tag+'_cover.json');dest.write_text(json.dumps(d,indent=2));v=verify(dest);out=dict(inp,center=list(map(str,center)),radii=list(map(str,radii)),source=dict(inp.get('source',{}),class_cover=str(dest),class_cover_sha256=v['sha256'],role='vollständiger äußerer Klassen-/Kachelschnitt; keine Zensusannahme'));cp=Path('data',a.tag+'_input.json');cp.write_text(json.dumps(out,indent=2));changes=[]
    for label in range(17):
        for axis in range(3):
            before=F(inp['radii'][3*label+axis]);after=radii[3*label+axis]
            if after<before:changes.append(dict(label=label,class_name=classes[guide['selected_assignment'][label][0]]['name'],axis=axis,before=float(before),after=float(after)))
    print(json.dumps(dict(status=v['status'],cover=str(dest),input=str(cp),changes=changes,cpu=time.process_time()-start,whole_test_node_closed=False)))
if __name__=='__main__':main()
