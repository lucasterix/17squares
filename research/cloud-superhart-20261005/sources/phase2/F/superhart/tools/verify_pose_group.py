"""Exakter unabhängiger Kompositionsprüfer geometrischer Posegruppen."""
import os,sys,json,hashlib,time,argparse
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import outer_bounds,T
from verify_poly_chart import verify as chart_verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(path):
    started=time.process_time();path=Path(path);d=json.loads(path.read_text());assert d['type']=='geometric_pose_group_exclusion_v1'
    assert F(d['T'])==T and d['slot_count']==17 and d['cut_upper']==16 and d['whole_test_node_closed'] is False
    N=d['grid'];assert type(N) is int and N>=2;angles=[[F(x) for x in a] for a in d['angle_bounds']]
    assert len(angles)==18 and all(a<b for a,b in angles)
    cp=Path(d['class_cover']);pp=Path(d['geometric_chart']);assert sha(cp)==d['class_cover_sha256'] and sha(pp)==d['geometric_chart_sha256']
    cover=json.loads(cp.read_text());chart=json.loads(pp.read_text());outer=outer_bounds(cover)
    assert chart['labels']==list(range(17)) and chart['n']==17
    assert d['classes']==cover['classes'] and len(d['slots'])==17
    raw=[[F(x) for x in axis] for rec in cover['slots'] for axis in rec['tile_bounds']]
    boxes=[[F(x)-F(y),F(x)+F(y)] for x,y in zip(chart['center'],chart['radii'])]
    mode=d['bound_mode']
    if mode=='embedded_class_cover':assert chart['class_pose_cover']==cover and boxes==raw
    elif mode=='outer_box_composition':
        assert 'class_pose_cover' not in chart and boxes==outer
        assert chart['source']['class_cover_sha256']==d['class_cover_sha256']
    else:raise AssertionError('bound mode')
    seen=set();counts=[0]*len(d['classes']);diameters=[]
    for i,slot in enumerate(d['slots']):
        assert slot['label']==i and slot['class']==cover['slots'][i]['class'] and slot['pose_options']
        ci=slot['class'];assert type(ci) is int and 0<=ci<len(counts);counts[ci]+=1
        tile=raw[3*i:3*i+3];dx=tile[0][1]-tile[0][0];dy=tile[1][1]-tile[1][0];diam=dx*dx+dy*dy;assert diam<1,'slot capacity one'
        assert str(diam)==slot['centre_diameter_squared'];diameters.append(diam)
        local=set()
        for pose in slot['pose_options']:
            assert len(pose)==4 and all(type(x) is int for x in pose)
            c,ab,ix,iy=pose;assert c==ci and 0<=ab<18 and 0<=ix<N and 0<=iy<N
            key=tuple(pose);assert key not in seen and key not in local,'disjoint selectors';local.add(key)
            b=[[T*ix/N,T*(ix+1)/N],[T*iy/N,T*(iy+1)/N],angles[ab]]
            assert all(lo<=a<=z<=hi for (lo,hi),(a,z) in zip(tile,b)),'pose enclosure'
        seen|=local
    assert counts==[c['n'] for c in d['classes']]
    result=chart_verify(pp);assert result['chart_closed'] and result['open_leaves']==0,'open geometric proof'
    out=dict(status='PASS_EXACT_POSE_GROUP_EXCLUSION',sha256=sha(path),geometric_chart_sha256=sha(pp),slots=17,listed_pose_options=len(seen),cut_upper=16,cpu=time.process_time()-started,whole_test_node_closed=False)
    path.with_name(path.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('certificate');a=p.parse_args();print(json.dumps(verify(a.certificate)))
