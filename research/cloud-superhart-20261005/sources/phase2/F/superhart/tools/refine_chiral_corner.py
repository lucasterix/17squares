"""Rationale äußere Restdomänen unter der bewiesenen chiralen Eck-Normalform."""
import argparse,json,hashlib,time
from pathlib import Path
from fractions import Fraction as F
from class_pose_cover import T
from refine_corner_normalform import extent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.source));proof='data/corner_good_roll.json';digest=sha(proof)
    for kind in ['python','js']:
        v=json.load(open(proof.replace('.json','_'+kind+'_verify.json')));assert v['status']=='PASS_EXACT_POSITIVE_LEFT_CORNER_ROLL' and v['sha256']==digest
    assert d['class_counts']==[3,1,6,4,3] and d['corner_normalization']['proof']=='data/corner_contact_constants.json'
    pieces=[];outer=[];empty=[];changed=[];corner_counts={}
    for i,(pose,oldparts) in enumerate(zip(d['pose_classes'],d['pose_pieces'])):
        new=[]
        if pose[0]!=0:new=oldparts
        else:
            role=d['pose_roles'][i];assert role in [1,2,3];sigma=-1 if role in [1,3] else 1
            for old in oldparts:
                b=[[F(v) for v in ax] for ax in old]
                for sign in [-1,1]:
                    p=[v[:] for v in b];p[2]=[max(b[2][0],F(0)),b[2][1]] if sign==1 else [b[2][0],min(b[2][1],F(0))]
                    if p[2][0]>p[2][1]:continue
                    lo=min(abs(x) for x in p[2]);hi=max(abs(x) for x in p[2]);hl,hh=extent(lo),extent(hi)
                    axis=1 if sign*sigma==1 else 0
                    right=role in [1,2] if axis==0 else role in [2,3];low,high=(T-hh,T-hl) if right else (hl,hh)
                    p[axis]=[max(p[axis][0],low),min(p[axis][1],high)]
                    if all(x<=y for x,y in p):new.append([[str(x) for x in ax] for ax in p])
                if b[2][0]<=0<=b[2][1]:
                    for axis in [0,1]:
                        p=[v[:] for v in b];p[2]=[F(0),F(0)];right=role in [1,2] if axis==0 else role in [2,3];wall=T-F(1,2) if right else F(1,2);p[axis]=[max(p[axis][0],wall),min(p[axis][1],wall)]
                        if all(x<=y for x,y in p):new.append([[str(x) for x in ax] for ax in p])
            new=[json.loads(x) for x in sorted({json.dumps(p) for p in new})]
        pieces.append(new)
        if not new:empty.append(i);outer.append(d['pose_outer_bounds'][i])
        else:
            bs=[[[F(v) for v in ax] for ax in p] for p in new];outer.append([[str(min(p[k][0] for p in bs)),str(max(p[k][1] for p in bs))] for k in range(3)])
        if oldparts!=new:changed.append(i)
        if pose[0]==0 and new:corner_counts[str(d['pose_roles'][i])]=corner_counts.get(str(d['pose_roles'][i]),0)+1
    out=dict(d,type='fixed_hug_chiral_corner_normalform_outer_domains_v1',pose_pieces=pieces,pose_outer_bounds=outer,empty_indices=empty,chiral_corner_normalization=dict(source=a.source,source_sha256=sha(a.source),proof=proof,proof_sha256=digest,local_angle_sign_by_corner={'1':-1,'2':1,'3':-1},source_domains_validity_replayed=False,changed_indices=changed))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(out));report=dict(domains=str(path),domains_sha256=sha(path),changed_variables=len(changed),empty_variables=len(empty),new_empty_variables=len(set(empty)-set(d['empty_indices'])),live_corner_variables=corner_counts,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'_domain_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
