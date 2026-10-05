"""Rationale äußere Posedomänen nach bewiesener Eck-Normalisierung.
Ausgangspunkt bleibt ein bedingt gültiger Domänensatz; dessen komplette
kontinuierliche Notwendigkeit wird hier nicht unabhängig neu geprüft.
"""
import argparse,json,hashlib,time
from pathlib import Path
from fractions import Fraction as F
from class_pose_cover import T

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def extent(t):return (1+2*t-t*t)/(2*(1+t*t))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.source));proof='data/corner_contact_constants.json';proofsha=sha(proof)
    for kind in ['python','js']:
        r=json.load(open(proof.replace('.json','_'+kind+'_verify.json')));assert r['status']=='PASS_EXACT_CORNER_CONTACT_CONSTANTS' and r['sha256']==proofsha
    assert d['class_counts']==[3,1,6,4,3]
    parts=[];outer=[];empty=[];changed=[];corner_counts={}
    for i,(pose,oldparts) in enumerate(zip(d['pose_classes'],d['pose_pieces'])):
        new=[]
        if pose[0]!=0:new=oldparts
        else:
            role=d['pose_roles'][i];assert role in [1,2,3]
            for old in oldparts:
                b=[[F(v) for v in ax] for ax in old];b[2]=[max(b[2][0],-F(9,50)),min(b[2][1],F(9,50))]
                if b[2][0]>b[2][1]:continue
                lo=min(abs(x) for x in b[2]) if b[2][0]*b[2][1]>0 else F(0);hi=max(abs(x) for x in b[2]);hl,hh=extent(lo),extent(hi)
                for axis in [0,1]:
                    right=role in [1,2] if axis==0 else role in [2,3]
                    low,high=(T-hh,T-hl) if right else (hl,hh)
                    p=[v[:] for v in b];p[axis]=[max(p[axis][0],low),min(p[axis][1],high)]
                    if all(x<=y for x,y in p):new.append([[str(x) for x in ax] for ax in p])
        parts.append(new)
        if not new:empty.append(i);outer.append(d['pose_outer_bounds'][i])
        else:
            bounds=[[[F(x) for x in ax] for ax in p] for p in new];hull=[[min(p[k][0] for p in bounds),max(p[k][1] for p in bounds)] for k in range(3)];outer.append([[str(x) for x in ax] for ax in hull])
        if new!=oldparts:changed.append(i)
        if pose[0]==0 and new:corner_counts[str(d['pose_roles'][i])]=corner_counts.get(str(d['pose_roles'][i]),0)+1
    result=dict(d,type='fixed_hug_corner_normalform_outer_domains_v1',pose_pieces=parts,pose_outer_bounds=outer,empty_indices=empty,
        corner_normalization=dict(source=a.source,source_sha256=sha(a.source),proof=proof,proof_sha256=proofsha,high_angle_proof='data/corner_straighten_018.json',high_angle_sha256=sha('data/corner_straighten_018.json'),changed_indices=changed,evidence='BEWIESENE Normalform; rational erzeugte Komposition, unabhängiger Replay erforderlich',source_domains_validity_replayed=False))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(result))
    out=dict(type='corner_normalform_pose_domain_pilot_v1',domains=str(path),domains_sha256=sha(path),source=a.source,source_sha256=sha(a.source),changed_variables=len(changed),old_empty_variables=len(d.get('empty_indices',[])),empty_variables=len(empty),new_empty_variables=len(set(empty)-set(d.get('empty_indices',[]))),live_corner_variables=corner_counts,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'_domain_report.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
