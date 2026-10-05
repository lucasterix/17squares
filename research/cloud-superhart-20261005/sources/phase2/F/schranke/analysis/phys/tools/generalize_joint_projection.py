"""Disjunkte vollständige Posegruppen für gemeinsame Projektionsbedingungen."""
import argparse,json,time,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from joint_projection_farkas import try_farkas,verify_record
from generalize_projection_chain import hull
from conditional_core_capacity import sha

def generalize(dom,raw,selected,inactive,max_trials=120,angle_neighbours=1):
    first=try_farkas(raw,selected)
    if first is None:return None
    ids=first['poses'];groups=[[i] for i in ids];boxes=[raw[i] for i in ids];proof=try_farkas(boxes,list(range(len(boxes))));assert proof is not None
    centres=np.asarray([[(a+b)/2 for a,b in row] for row in raw],float);candidates=[]
    for slot,i in enumerate(ids):
        p=dom['pose_classes'][i];r=dom['pose_roles'][i]
        for j,v in enumerate(dom['pose_classes']):
            if j in inactive or j in ids or not dom['pose_pieces'][j] or v[0]!=p[0] or dom['pose_roles'][j]!=r or abs(v[1]-p[1])>angle_neighbours:continue
            if min(raw[i][2][0],raw[j][2][0])<0<max(raw[i][2][1],raw[j][2][1]):continue
            delta=centres[j]-centres[i];candidates.append((float(delta[0]**2+delta[1]**2+16*delta[2]**2),slot,j))
    candidates.sort();trials=accepted=0;used=set(ids)
    for score,slot,j in candidates:
        if trials>=max_trials:break
        if j in used:continue
        trials+=1;proposal=groups[slot]+[j];newbox=hull(raw,proposal);test=list(boxes);test[slot]=newbox;q=try_farkas(test,list(range(len(test))))
        if q is not None:groups[slot]=proposal;boxes=test;proof=q;used.add(j);accepted+=1
    verify_record(boxes,proof)
    return dict(groups=[dict(poses=sorted(g),outer_bounds=[[str(v) for v in a] for a in b]) for g,b in zip(groups,boxes)],proof=proof,trials=trials,accepted=accepted,forbidden_combinations=math.prod(len(groups[i]) for i in proof['poses']))

def verify(dom,d):
    assert d['type']=='grouped_joint_rational_projection_farkas_v1' and d['whole_test_node_closed'] is False;raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']];boxes=[];seen=set()
    for g in d['groups']:
        ids=g['poses'];assert ids and len(ids)==len(set(ids)) and all(type(i) is int and 0<=i<len(raw) for i in ids) and not seen.intersection(ids);seen.update(ids);b=[[F(v) for v in a] for a in g['outer_bounds']];assert b==hull(raw,ids);boxes.append(b)
        for i in ids:
            assert dom['pose_pieces'][i]
            for part in dom['pose_pieces'][i]:assert all(b[k][0]<=F(part[k][0])<=F(part[k][1])<=b[k][1] for k in range(3))
    verify_record(boxes,d['proof']);assert d['forbidden_combinations']==math.prod(len(d['groups'][i]['poses']) for i in d['proof']['poses'])

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--source');p.add_argument('--windows',type=int,default=3);p.add_argument('--trials',type=int,default=120);p.add_argument('--tag',required=True);p.add_argument('--verify');a=p.parse_args();start=time.process_time();dom=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']]
    if a.verify:
        d=json.load(open(a.verify));assert d['domains_sha256']==sha(a.domains);verify(dom,d);out=dict(status='PASS_EXACT_GROUPED_JOINT_PROJECTION_FARKAS',certificate_sha256=sha(a.verify),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    source=json.load(open(a.source));steps=[]
    for index,r in enumerate(source['cards'][:a.windows]):
        q=generalize(dom,raw,r['poses'],set(dom['empty_indices']),a.trials);assert q is not None;q.update(type='grouped_joint_rational_projection_farkas_v1',domains=a.domains,domains_sha256=sha(a.domains),source_collection=a.source,source_collection_sha256=sha(a.source),source_card_index=index,whole_test_node_closed=False);verify(dom,q);path=Path('data',a.tag+'_s'+str(index)+'.json');path.write_text(json.dumps(q,indent=2));steps.append(dict(certificate=str(path),certificate_sha256=sha(path),group_sizes=[len(g['poses']) for g in q['groups']],used_groups=q['proof']['poses'],forbidden_combinations=q['forbidden_combinations'],cpu=time.process_time()-start));print('STEP '+json.dumps(steps[-1]),flush=True)
    out=dict(type='grouped_joint_projection_pilot_v1',steps=steps,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
