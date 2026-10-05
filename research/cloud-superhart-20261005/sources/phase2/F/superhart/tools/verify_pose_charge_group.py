"""Exakter Python-Kompositionsprüfer eines räumlichen Gruppen-Ladungsschlusses."""
import os,sys,json,hashlib,time,argparse,contextlib,io
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import outer_bounds,T
from export_pose_charge_group import positive_pieces,band_pieces
from verify_classprofile_rules import main as audit

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def structure(d):
    assert d['type'] in ['charge_pose_group_exclusion_v1','charge_pose_pattern_exclusion_v1','charge_pose_band_pattern_exclusion_v1'] and F(d['T'])==T
    free=d.get('free_labels',[]);assert all(type(i) is int and 0<=i<17 for i in free) and len(set(free))==len(free)
    if d['type']=='charge_pose_group_exclusion_v1':assert not free
    else:assert free and len(free)<17 and d['fixed_slot_count']==17-len(free)
    assert d['slot_count']==17 and d['cut_upper']==16-len(free) and d['whole_test_node_closed'] is False
    cp=Path(d['class_cover']);wp=Path(d['weight_certificate']);assert sha(cp)==d['class_cover_sha256'] and sha(wp)==d['weight_certificate_sha256']
    cover=json.loads(cp.read_text());cert=json.loads(wp.read_text());bounds=outer_bounds(cover)
    assert d['classes']==cover['classes'] and len(d['slots'])==17 and F(cert['target'])==T
    N=d['grid'];assert type(N) is int and N>=2;angles=[[F(x) for x in a] for a in d['angle_bounds']];assert len(angles)==18 and all(a<b for a,b in angles)
    assert cert['profile']==[0]*len(cert['classes'])
    seen=set();counts=[0]*len(d['classes']);seenpieces={}
    for i,slot in enumerate(d['slots']):
        ci=slot['class'];assert type(ci) is int and 0<=ci<len(counts) and slot['label']==i and ci==cover['slots'][i]['class'];counts[ci]+=1
        tile=[[F(x) for x in ax] for ax in cover['slots'][i]['tile_bounds']];diam=(tile[0][1]-tile[0][0])**2+(tile[1][1]-tile[1][0])**2
        if i not in free:assert diam<1 and str(diam)==slot['centre_diameter_squared'] and slot['pose_options']
        else:assert slot['pose_options']==[]
        local=set()
        for pose in slot['pose_options']:
            assert len(pose)==4 and all(type(x) is int for x in pose);c,ab,ix,iy=pose;assert c==ci and 0<=ab<18 and 0<=ix<N and 0<=iy<N
            key=tuple(pose);assert key not in seen and key not in local;local.add(key)
            b=[[T*ix/N,T*(ix+1)/N],[T*iy/N,T*(iy+1)/N],angles[ab]];assert all(lo<=a<=z<=hi for (lo,hi),(a,z) in zip(tile,b))
        seen|=local;expected=(band_pieces(cover['classes'][ci],slot['pose_options'],N,d['angle_bounds']) if d['type']=='charge_pose_band_pattern_exclusion_v1' else positive_pieces(bounds[3*i:3*i+3])) if i not in free else [(list(map(F,cover['classes'][ci]['box'])),F(0),F(20711,50000))];ids=[]
        for box,lo,hi in expected:
            key=tuple(box)+(lo,hi)
            if key not in seenpieces:seenpieces[key]=len(seenpieces)
            ids.append(seenpieces[key])
        assert slot['piece_class_indices']==ids
        for j,(box,lo,hi) in zip(ids,expected):
            cl=cert['classes'][j];assert list(map(F,cl['box']))==box and F(cl['chain_start'])==lo and F(cl['chain_end'])==hi
    assert len(seenpieces)==len(cert['classes']) and counts==[c['n'] for c in d['classes']]
    return cert,len(seen)

def verify(path):
    start=time.process_time();path=Path(path);d=json.loads(path.read_text());cert,count=structure(d);stream=io.StringIO()
    base=Path(os.environ['KLEDDAMAG_SRC']).parent/'certificate.json'
    with contextlib.redirect_stdout(stream):assert audit(d['weight_certificate'],str(base),True)
    report=json.loads(stream.getvalue());assert report['status']=='PASS_EXACT_CLASS_MINIMA' and report['certificate_sha256']==d['weight_certificate_sha256']
    g=[r['gamma'] for r in report['classes']];assert all(type(v) is int for v in g)
    minima=[min(g[j] for j in s['piece_class_indices']) for s in d['slots']];total=sum(minima);budget=report['budget_units'];assert total>budget,'group charge does not exclude'
    out=dict(status='PASS_EXACT_POSE_CHARGE_BAND_PATTERN_EXCLUSION' if d['type']=='charge_pose_band_pattern_exclusion_v1' else ('PASS_EXACT_POSE_CHARGE_PATTERN_EXCLUSION' if d['type']=='charge_pose_pattern_exclusion_v1' else 'PASS_EXACT_POSE_CHARGE_GROUP_EXCLUSION'),sha256=sha(path),weight_certificate_sha256=d['weight_certificate_sha256'],slot_minima=minima,sum_slot_minima=total,budget_units=budget,surplus_units=total-budget,slots=17,fixed_slot_count=17-len(d.get('free_labels',[])),listed_pose_options=count,cut_upper=d['cut_upper'],cpu=time.process_time()-start,whole_test_node_closed=False,component=report)
    path.with_name(path.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('certificate');a=p.parse_args();print(json.dumps(verify(a.certificate)))
