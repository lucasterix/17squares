"""Bewiesene Klassenhypothesen erst unter vorhandenen offenen Blättern einsetzen."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
from verify_poly_chart import verify
from class_pose_cover import outer_bounds
def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('cover');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();path=Path(a.source);d=json.loads(path.read_text());cover=json.loads(Path(a.cover).read_text());bounds=outer_bounds(cover);tiles=[[F(x) for x in axis] for rec in cover['slots'] for axis in rec['tile_bounds']];assert tiles==[[F(c)-F(r),F(c)+F(r)] for c,r in zip(d['center'],d['radii'])];tasks=[];v=verify(path,on_open=lambda name,rows,used,c,r,pairs:tasks.append((name,c,r)));j=json.loads(path.with_name(path.stem+'_js_verify.json').read_text());assert j['certificate_sha256']==v['certificate_sha256'];assert 'class_pose_cover' not in d;d['class_pose_cover']=cover;empty=0;changes=[]
    for name,c,r in tasks:
        intervals=[[max(x-y,a),min(x+y,b)] for x,y,(a,b) in zip(c,r,bounds)];bad=[i for i,(x,y) in enumerate(intervals) if x>y]
        if bad:d['nodes'][name]=dict(kind='class_pose_empty');empty+=1
        else:
            child=name+'.class';d['nodes'][name]=dict(kind='class_pose_restrict',child=child);d['nodes'][child]=dict(kind='open');changes.append(dict(path=child,changed_coordinates=sum(b-a<2*r[i] for i,(a,b) in enumerate(intervals))))
    d['closed_leaves']+=empty;d['open_leaves']-=empty;d['chart_closed']=d['open_leaves']==0;d['class_restriction_statistics']=dict(source_sha256=v['certificate_sha256'],empty=empty,remaining=len(changes),cpu=time.process_time()-start);dest=Path('data',a.tag+'.json');dest.write_text(json.dumps(d,indent=2));Path('data',a.tag+'_changes.json').write_text(json.dumps(changes,indent=2));print('RESULT '+json.dumps(dict(certificate=str(dest),closed=d['closed_leaves'],open=d['open_leaves'],statistics=d['class_restriction_statistics'],whole_test_node_closed=False)),flush=True)
if __name__=='__main__':main()
