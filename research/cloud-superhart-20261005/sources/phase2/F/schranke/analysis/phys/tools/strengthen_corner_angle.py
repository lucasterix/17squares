"""Rationale Posenkomposition nach stärkerer existenzwahrender Eck-Begradigung.
Die Packung wird neu normalisiert; einzelne ursprüngliche Posen müssen nicht
erhalten bleiben. Die gemeinsame Klassenüberdeckung ist Voraussetzung.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
from conditional_core_capacity import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('proof');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));pr=json.load(open(a.proof));digest=sha(a.proof);bound=F(pr['lo']);assert pr['type']=='high_angle_corner_straightening_v1' and pr['full_angle_range_proved'] and pr['whole_test_node_closed'] is False and 0<bound<=F(9,50)
    for k in ['python','js']:
        v=json.load(open(a.proof.replace('.json','_'+k+'_verify.json')));assert v['status']=='PASS_EXACT_HIGH_CORNER_STRAIGHTENING' and v['sha256']==digest
    parts=[];outer=[];empty=[];changed=[]
    for i,(pose,oldparts) in enumerate(zip(d['pose_classes'],d['pose_pieces'])):
        new=[]
        if pose[0]!=0:new=oldparts
        else:
            for old in oldparts:
                b=[[F(x) for x in ax] for ax in old];b[2]=[max(b[2][0],-bound),min(b[2][1],bound)]
                if b[2][0]<=b[2][1]:new.append([[str(x) for x in ax] for ax in b])
        parts.append(new)
        if not new:empty.append(i);outer.append(d['pose_outer_bounds'][i])
        else:
            bs=[[[F(x) for x in ax] for ax in b] for b in new];outer.append([[str(min(b[k][0] for b in bs)),str(max(b[k][1] for b in bs))] for k in range(3)])
        if new!=oldparts:changed.append(i)
    out=dict(d,type='strengthened_corner_angle_pose_domains_v1',pose_pieces=parts,pose_outer_bounds=outer,empty_indices=empty,high_angle_strengthening=dict(source=a.domains,source_sha256=sha(a.domains),proof=a.proof,proof_sha256=digest,half_angle_upper=str(bound),changed_indices=changed,source_domains_validity_replayed=False));f=Path('data',a.tag+'_domains.json');f.write_text(json.dumps(out));r=dict(domains=str(f),domains_sha256=sha(f),changed_variables=len(changed),new_empty_variables=len(set(empty)-set(d['empty_indices'])),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'_domain_report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))

if __name__=='__main__':main()
