"""Lokale Ketten auf ganze disjunkte Posegruppen erweitern.
Jede Aufnahme erfordert erneut einen vollständigen rationalen Kettenschluss.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from projection_chain import try_chain,verify_record
from conditional_core_capacity import sha

def hull(raw,ids):
    return [[min(raw[i][k][0] for i in ids),max(raw[i][k][1] for i in ids)] for k in range(3)]

def generalize(dom,raw,selected,inactive,max_trials=120,angle_neighbours=0,wall_height=False,rational_directions=False):
    finder=try_chain;replay=verify_record
    if wall_height:
        from wall_height_chain import try_chain as finder,verify_record as replay
    if rational_directions:
        from rational_direction_chain import try_chain as finder,verify_record as replay
    first=finder(raw,selected)
    if first is None:return None
    ids=first['poses'];groups=[[i] for i in ids];boxes=[raw[i] for i in ids];proof=finder(boxes,list(range(len(boxes))));assert proof is not None
    centres=np.asarray([[(a+b)/2 for a,b in row] for row in raw],float);candidates=[]
    for slot,i in enumerate(ids):
        p=dom['pose_classes'][i];r=dom['pose_roles'][i]
        for j,v in enumerate(dom['pose_classes']):
            if j in inactive or j in ids or not dom['pose_pieces'][j] or v[0]!=p[0] or dom['pose_roles'][j]!=r or abs(v[1]-p[1])>angle_neighbours:continue
            merged_lo=min(raw[i][2][0],raw[j][2][0]);merged_hi=max(raw[i][2][1],raw[j][2][1])
            if merged_lo<0<merged_hi:continue
            delta=centres[j]-centres[i];score=float(delta[0]**2+delta[1]**2+16*delta[2]**2)
            candidates.append((score,slot,j))
    candidates.sort();trials=0;accepted=0;used=set(ids)
    for score,slot,j in candidates:
        if trials>=max_trials:break
        if j in used:continue
        trials+=1;proposal=groups[slot]+[j];newbox=hull(raw,proposal);test=list(boxes);test[slot]=newbox;q=finder(test,list(range(len(test))))
        if q is not None:groups[slot]=proposal;boxes=test;proof=q;used.add(j);accepted+=1
    # Der letzte Kreis kann weniger Gruppen verwenden. Seine Indizes bleiben
    # unverändert; alle gespeicherten Gruppen sind disjunkt und nicht leer.
    replay(boxes,proof)
    return dict(groups=[dict(poses=sorted(g),outer_bounds=[[str(v) for v in axis] for axis in b]) for g,b in zip(groups,boxes)],chain=proof,trials=trials,accepted=accepted,projection_method='rational_direction_wall_height_v1' if rational_directions else 'wall_height_v1' if wall_height else 'constant_box_v1',forbidden_combinations=__import__('math').prod(len(groups[i]) for i in proof['poses']))

def verify(dom,rec):
    raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']];boxes=[];seen=set()
    assert rec['type']=='grouped_projection_chain_v1' and rec['whole_test_node_closed'] is False
    for g in rec['groups']:
        ids=g['poses'];assert ids and len(ids)==len(set(ids)) and all(type(i) is int and 0<=i<len(raw) for i in ids) and not seen.intersection(ids);seen.update(ids)
        b=[[F(v) for v in axis] for axis in g['outer_bounds']];assert b==hull(raw,ids);boxes.append(b)
        for i in ids:
            assert dom['pose_pieces'][i]
            for part in dom['pose_pieces'][i]:assert all(b[k][0]<=F(part[k][0])<=F(part[k][1])<=b[k][1] for k in range(3))
    method=rec.get('projection_method','constant_box_v1');assert method in ['constant_box_v1','wall_height_v1','rational_direction_wall_height_v1']
    if method=='rational_direction_wall_height_v1':
        from rational_direction_chain import verify_record as replay
        replay(boxes,rec['chain'])
    elif method=='wall_height_v1':
        from wall_height_chain import verify_record as replay
        replay(boxes,rec['chain'])
    else:verify_record(boxes,rec['chain'])
    assert rec['forbidden_combinations']==__import__('math').prod(len(rec['groups'][i]['poses']) for i in rec['chain']['poses'])

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--chains');p.add_argument('--tag',required=True);p.add_argument('--verify');p.add_argument('--windows',type=int,default=10);p.add_argument('--trials',type=int,default=120);p.add_argument('--angle-neighbours',type=int,default=0);p.add_argument('--wall-height',action='store_true');a=p.parse_args();start=time.process_time();dom=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in dom['pose_outer_bounds']]
    if a.verify:
        d=json.load(open(a.verify));assert d['domains_sha256']==sha(a.domains);verify(dom,d);out=dict(status='PASS_EXACT_GROUPED_PROJECTION_CHAIN',certificate_sha256=sha(a.verify),cpu=time.process_time()-start,whole_test_node_closed=False);Path(a.verify).with_name(Path(a.verify).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));return
    source=json.load(open(a.chains));out=[];seen=set()
    for index,chain in enumerate(source['chains']):
        if 'source_input' in chain:continue
        key=(tuple(chain['poses']),chain['projection'])
        if key in seen:continue
        seen.add(key)
        if len(out)>=a.windows:break
        step=len(out);q=generalize(dom,raw,chain['poses'],set(dom['empty_indices']),a.trials,a.angle_neighbours,a.wall_height);assert q is not None
        q.update(type='grouped_projection_chain_v1',domains=a.domains,domains_sha256=sha(a.domains),source_chain_collection=a.chains,source_chain_collection_sha256=sha(a.chains),source_chain_index=index,whole_test_node_closed=False);verify(dom,q);path=Path('data',a.tag+'_s'+str(step)+'.json');path.write_text(json.dumps(q,indent=2));out.append(dict(certificate=str(path),sha256=sha(path),group_sizes=[len(g['poses']) for g in q['groups']],used_groups=q['chain']['poses'],combinations=q['forbidden_combinations'],trials=q['trials'],cpu=time.process_time()-start));print('STEP '+json.dumps(out[-1]),flush=True)
    r=dict(type='grouped_projection_chain_pilot_v1',steps=out,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(r,indent=2));print('RESULT '+json.dumps(r),flush=True)

if __name__=='__main__':main()
