"""Vollständige physische Bildüberdeckung eines gebundenen Klassenknotens.

Nur rationale geometrische Paare/Ketten werden zur Auswahlprüfung verwendet.
Die Wahl der behaltenen Klassen ist frei (Unterpackungslemma).
"""
import argparse, json, time, math, resource, subprocess, sys, os
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from conditional_core_capacity import sha
from wall_height_pairs import witness, exact
from rational_direction_chain import try_chain, verify_record
from joint_projection_farkas import try_farkas, verify_record as verify_joint
from local_cadical import LocalSolver
from verify_poly_chart import verify as verify_poly
from adjacent_wall_tilt_caps import image as d4_image
from verify_geometry import verify as verify_geometry,js_checker

T=Q(4675530093604551,10**15); THI=Q(20711,50000)

def images(c):
    b=list(map(Q,c['box']));lo=Q(c['k0'],6000);hi=min(Q(c['k1'],6000),THI)
    out=[]
    for g in range(8):
        pts=[]
        for xx in (b[0],b[1]):
            for yy in (b[2],b[3]):
                x,y=xx,yy
                for _ in range(g%4):x,y=T-y,x
                if g>=4:x,y=y,x
                pts.append((x,y))
        iv=[lo,hi] if g<4 else [-hi,-lo]
        out.append([[min(p[0] for p in pts),max(p[0] for p in pts)],
                    [min(p[1] for p in pts),max(p[1] for p in pts)],iv])
    return out

def build(classes,keep):
    raw=[];slots=[];origin=[]
    for k in keep:
        c=classes[k]
        for rank in range(c['n']):
            ids=[]
            for g,b in enumerate(images(c)):
                ids.append(len(raw));raw.append(b);origin.append([k,rank,g])
            slots.append(ids)
    return raw,slots,origin

def find_assignment(slots,conflicts,nogoods,origin=None,cap=10000000,group_nogoods=None,image_rank=None):
    selected=[];visited=0
    def dfs(s):
        nonlocal visited
        visited+=1
        if visited>cap:raise TimeoutError('finite image enumeration cap')
        if s==len(slots):return selected.copy()
        for pose in ([slots[0][0]] if s==0 else slots[s]):
            if s and origin is not None and origin[pose][0]==origin[selected[-1]][0] and (image_rank or list(range(8)))[origin[pose][2]]<(image_rank or list(range(8)))[origin[selected[-1]][2]]:continue
            if any((min(pose,q),max(pose,q)) in conflicts for q in selected):continue
            selected.append(pose);ss=set(selected)
            if not any(set(g).issubset(ss) for g in nogoods) and not any(all(any(p in ss for p in group) for group in ng) for ng in (group_nogoods or [])):
                r=dfs(s+1)
                if r is not None:return r
            selected.pop()
        return None
    return dfs(0),visited

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--census-file',default='data/focus_open_nodes_census.json');ap.add_argument('--index',type=int,required=True);ap.add_argument('--tag',required=True);ap.add_argument('--cpu-limit',type=float,default=90);ap.add_argument('--max-cards',type=int,default=1000);ap.add_argument('--min-local',type=int,default=8);ap.add_argument('--all-classes',action='store_true');ap.add_argument('--poly-node-limit',type=int,default=0);ap.add_argument('--initial-chart');ap.add_argument('--resume-cover');ap.add_argument('--corner-normal-form',action='store_true');ap.add_argument('--d4-subpacks',action='store_true');ap.add_argument('--all-copy-subsets',action='store_true');ap.add_argument('--subset-first',action='store_true');ap.add_argument('--wall-tilt-caps',action='store_true');ap.add_argument('--refine-options-first',action='store_true');ap.add_argument('--refine-angle-contracts',type=int,default=0);ap.add_argument('--refine-max-depth',type=int,default=24);ap.add_argument('--refine-cpu-limit',type=float,default=0);ap.add_argument('--poly-bootstrap',type=int,default=1);ap.add_argument('--physical-copy-order',action='store_true');ap.add_argument('--symmetric-small-angles',action='store_true');ap.add_argument('--contact-substitute',action='store_true');ap.add_argument('--corner-contact-normal-form',action='store_true');ap.add_argument('--poly-cpu-limit',type=float,default=180);a=ap.parse_args();start=time.process_time();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    def cpu():
        u=resource.getrusage(resource.RUSAGE_CHILDREN)
        return time.process_time()-start+u.ru_utime+u.ru_stime-usage.ru_utime-usage.ru_stime
    census=json.load(open(a.census_file));r=census[a.index];original=r['classes'];classes=json.loads(json.dumps(original));normalizations=[]
    if a.corner_normal_form or a.corner_contact_normal_form:
        cert='data/corner_straighten_017.json';assert sha(cert)=='2474c72e48853345e3b7d722c7b23b9e33f8b4851c8d26b63c30ebd42e603883'
        cp=subprocess.run(['/opt/homebrew/bin/node','tools/verify_corner_straighten.js',cert],capture_output=True,text=True);assert cp.returncode==0,cp.stderr
        for k,c in enumerate(classes):
            b=list(map(Q,c['box']))
            if c['k0']==0 and c['k1']>1020 and 0<=b[0]<=Q(1,2)<=b[1]<=Q(4,5) and 0<=b[2]<=Q(1,2)<=b[3]<=Q(4,5):
                normalizations.append(dict(class_index=k,original_k1=c['k1'],new_k1=1020,certificate=cert,sha256=sha(cert)));c['k1']=1020
    wall_tightenings=[]
    for k,c in enumerate(classes):
        b=list(map(Q,c['box']));lo=Q(c['k0'],6000);hi=min(Q(c['k1'],6000),THI);h=lambda t:(1-t*t+2*t)/(2*(1+t*t));minimum=min(h(lo),h(hi));clipped=[max(b[0],minimum),min(b[1],T-minimum),max(b[2],minimum),min(b[3],T-minimum)]
        assert clipped[0]<=clipped[1] and clipped[2]<=clipped[3], 'empty class after exact wall clipping'
        if b!=clipped:wall_tightenings.append(dict(class_index=k,minimum_height=str(minimum),original_box=c['box'],new_box=list(map(str,clipped))));c['box']=list(map(str,clipped))
    contact_normalizations=[];contact_classes=set()
    if a.corner_contact_normal_form:
        contact_cert='data/corner_contact_constants.json';roll_cert='data/corner_good_roll.json'
        for verifier,cert in [('tools/verify_corner_contact.js',contact_cert),('tools/verify_corner_good_roll.js',roll_cert)]:
            cp=subprocess.run(['/opt/homebrew/bin/node',verifier,cert],capture_output=True,text=True);assert cp.returncode==0,cp.stderr
        for k,c in enumerate(classes):
            orig=list(map(Q,original[k]['box']));b=list(map(Q,c['box']))
            if c['k0']==0 and c['k1']<=1020 and orig[0]==orig[2] and orig[1]==orig[3] and 0<=orig[0]<=Q(1,2)<=orig[1]<=Q(4,5):
                h=lambda t:(1-t*t+2*t)/(2*(1+t*t));hi=Q(c['k1'],6000)
                clipped=[b[0],b[1],b[2],min(b[3],h(hi))]
                contact_normalizations.append(dict(class_index=k,original_box=c['box'],new_box=list(map(str,clipped)),contact_certificate=contact_cert,contact_sha256=sha(contact_cert),roll_certificate=roll_cert,roll_sha256=sha(roll_cert)))
                c['box']=list(map(str,clipped));contact_classes.add(k)
    keep=[]
    for k,c in enumerate(classes):
        b=list(map(Q,c['box']));w=max(b[1]-b[0],b[3]-b[2]);ang=2*(math.atan(float(min(Q(c['k1'],6000),THI)))-math.atan(c['k0']/6000))
        if w<=Q(3,25) and ang<=math.radians(8):keep.append(k)
    if a.all_classes:keep=list(range(len(classes)))
    assert sum(classes[k]['n'] for k in keep)>=a.min_local
    # The first class is the symmetry anchor; selecting it entails no extra hypothesis.
    copy_order=[0,4,1,7,2,6,3,5] if a.physical_copy_order else list(range(8));image_rank=[copy_order.index(g) for g in range(8)]
    raw,slots,origin=build(classes,keep);snapshot=Path('data/focus_sources',r['source_sha256']+'.json');snapshot.parent.mkdir(exist_ok=True)
    if not snapshot.exists():
        assert sha(r['source'])==r['source_sha256'];snapshot.write_bytes(Path(r['source']).read_bytes())
    assert sha(snapshot)==r['source_sha256']
    pose_contacts=[]
    for k,rank,g in origin:
        if k not in contact_classes:pose_contacts.append(None);continue
        axis=1;m=Q(0);kap=1
        for _ in range(g%4):
            if axis==0:axis=1
            else:axis=0;m=T-m;kap=-kap
        if g>=4:axis=1-axis
        pose_contacts.append(dict(axis=axis,m=str(m),kappa=kap,sigma=1 if g<4 else -1))
    source=dict(type='tied_d4_projection_domains_v1',family=r['family'],node_id=r['id'],source=str(snapshot),original_source=r['source'],source_sha256=r['source_sha256'],classes=classes,original_classes=original,normalizations=normalizations,wall_tightenings=wall_tightenings,contact_normalizations=contact_normalizations,pose_contacts=pose_contacts,copy_order=copy_order,keep=keep,T=str(T),pose_origin=origin,slots=slots,pose_outer_bounds=[[[str(v) for v in axis] for axis in b] for b in raw]);dp=Path('data',a.tag+'_domains.json');dp.write_text(json.dumps(source,indent=2))
    num=np.asarray(raw,float);pairs=[];disk_pairs=[];conflicts=set();same_slot={i:s for s,ids in enumerate(slots) for i in ids}
    for i in range(len(raw)):
        for j in range(i):
            if same_slot[i]==same_slot[j]:continue
            dx=max(abs(raw[i][0][0]-raw[j][0][1]),abs(raw[i][0][1]-raw[j][0][0]));dy=max(abs(raw[i][1][0]-raw[j][1][1]),abs(raw[i][1][1]-raw[j][1][0]))
            if dx*dx+dy*dy<1:
                disk_pairs.append([j,i]);conflicts.add((j,i));continue
            ok,records=witness(num[j],num[i])
            if not ok:continue
            proof=exact(raw[j],raw[i],records)
            if proof is not None:pairs.append(dict(pair=[j,i],directions=proof));conflicts.add((j,i))
    pp=Path('data',a.tag+'_pairs.json');pp.write_text(json.dumps(dict(type='unit_wall_tensor_pair_conflicts_v1',T=str(T),domains=str(dp),domains_sha256=sha(dp),pairs=pairs,whole_test_node_closed=False),indent=2))
    print('PAIRS '+json.dumps(dict(index=a.index,family=r['family'],kept=len(slots),pairs=len(pairs),disk_pairs=len(disk_pairs),cpu=cpu())),flush=True)
    cards=[];nogoods=[];group_nogoods=[];steps=[];status='CPU_LIMIT';unclosed=None
    def admit_poly(path,asg):
        asg=asg.copy()
        for k in keep:
            rows=[s for s,i in enumerate(asg) if origin[i][0]==k]
            ordered=sorted(rows,key=lambda s:image_rank[origin[asg[s]][2]])
            destinations=sorted(same_slot[asg[s]] for s in rows)
            for s,destination in zip(ordered,destinations):asg[s]=slots[destination][origin[asg[s]][2]]
        d=json.load(open(path));assert 'class_pose_cover' not in d
        assert d['chart_closed'] and d['open_leaves']==0 and d['n']==len(asg) and d['labels']==list(range(len(asg)))
        rebuilt=[[[Q(d['center'][3*s+k])-Q(d['radii'][3*s+k]),Q(d['center'][3*s+k])+Q(d['radii'][3*s+k])] for k in range(3)] for s in range(len(asg))];assert all(rebuilt[s][k][0]<=raw[i][k][0]<=raw[i][k][1]<=rebuilt[s][k][1] for s,i in enumerate(asg) for k in range(3))
        if d.get('wall_contacts'):
            expected=[dict(square=s,**pose_contacts[i]) for s,i in enumerate(asg) if pose_contacts[i] is not None]
            assert d['wall_contacts']==expected,'contact chart hypothesis binding'
        p=verify_geometry(path);assert p['chart_closed'] and p['open_leaves']==0
        cp=subprocess.run(['/opt/homebrew/bin/node',js_checker(d['type']),str(path)],capture_output=True,text=True);assert cp.returncode==0,cp.stderr
        js=json.loads(cp.stdout);assert js['certificate_sha256']==sha(path) and js['chart_closed'] and js['open_leaves']==0
        admitted=[]
        if not d.get('wall_contacts'):
            for g in (range(8) if a.d4_subpacks and len(asg)<len(slots) else [0]):
                windows=[d4_image(b,g,T) for b in rebuilt];mapped=asg.copy()
                if a.all_copy_subsets and len(asg)<len(slots):
                    from free_product_cards import generate
                    for card in generate(path,sha(path),windows,asg,raw,slots,origin,image_rank,g):
                        admitted.append(card);cards.append(card);group_nogoods.append(card['groups'])
                    continue
                for k in keep:
                    rows=[s for s,i in enumerate(asg) if origin[i][0]==k]
                    destinations=sorted(same_slot[asg[s]] for s in rows)
                    candidates={s:[j for j in slots[destinations[0]] if all(windows[s][axis][0]<=raw[j][axis][0]<=raw[j][axis][1]<=windows[s][axis][1] for axis in range(3))] for s in rows} if rows else {}
                    assert all(candidates.values())
                    rows.sort(key=lambda s:min(image_rank[origin[j][2]] for j in candidates[s]))
                    for s,destination in zip(rows,destinations):
                        gg=min(candidates[s],key=lambda j:image_rank[origin[j][2]])
                        mapped[s]=slots[destination][origin[gg][2]]
                groups=[[j for j in slots[same_slot[i]] if all(windows[s][k][0]<=raw[j][k][0]<=raw[j][k][1]<=windows[s][k][1] for k in range(3))] for s,i in enumerate(mapped)]
                assert all(groups)
                card=dict(kind='poly_d4_box_product' if g else 'poly_box_product',path=str(path),sha256=sha(path),groups=groups,poses=mapped)
                if g:card['g']=g
                admitted.append(card);cards.append(card);group_nogoods.append(groups)
        else:
            card=dict(kind='poly',path=str(path),sha256=sha(path),poses=asg.copy());cards.append(card);nogoods.append(asg.copy());admitted.append(card)
        return admitted[0]
    if a.initial_chart:
        d=json.load(open(a.initial_chart));asg=d['source']['selected'];admit_poly(a.initial_chart,asg)
    if a.resume_cover:
        previous=json.load(open(a.resume_cover))
        for card in previous['cards']:
            if card['kind'] in ['poly','poly_box_product','poly_d4_box_product']:
                if card['kind']=='poly_d4_box_product':continue
                assert sha(card['path'])==card['sha256'];admit_poly(card['path'],card['poses'])
            elif card['kind']=='chain':
                verify_record(raw,card['proof']);cards.append(card);nogoods.append(card['proof']['poses'])
            elif card['kind']=='joint':
                verify_joint(raw,card['proof']);cards.append(card);nogoods.append(card['proof']['poses'])
            else:raise AssertionError('unknown resume card')
        print('RESUME '+json.dumps(dict(cards=len(cards),cpu=cpu())),flush=True)
    def run_geometry(asg,step,sub=False):
        b=[raw[i] for i in asg];contacts=[dict(square=s,**pose_contacts[i]) for s,i in enumerate(asg) if pose_contacts[i] is not None];tag=a.tag+('_subpoly' if sub else '_poly')+str(step);inp=Path('data',tag+'_input.json');outer=json.loads(json.dumps([[[str(v) for v in axis] for axis in box] for box in b]))
        if a.symmetric_small_angles and not contacts:
            for box in outer:
                lo,hi=map(Q,box[2])
                if min(abs(lo),abs(hi))==0 and max(abs(lo),abs(hi))<=Q(1,20):box[2]=[str(-max(abs(lo),abs(hi))),str(max(abs(lo),abs(hi)))]
        outer=[[[Q(v) for v in axis] for axis in box] for box in outer]
        inp.write_text(json.dumps(dict(type='geometric_contact_poly_input_v1' if contacts else 'geometric_local_poly_input_v1',wall_contacts=contacts,labels=list(range(len(b))),center=[str(sum(axis)/2) for v in outer for axis in v],radii=[str((axis[1]-axis[0])/2) for v in outer for axis in v],source=dict(tied_domains=str(dp),selected=asg)),indent=2))
        runinp=inp;angle_path=None
        if os.environ.get('TIED_CAVITY_ANGLES')=='1' and not sub:
            from tilt_core_cavity import generate_angle
            target=max(range(len(outer)),key=lambda s:outer[s][2][1]-outer[s][2][0])
            if outer[target][2][1]-outer[target][2][0]>Q(1,20):
                angle_path,ar=generate_angle(str(inp),tag+'_core_angles',target,16)
                cp=subprocess.run(['/opt/homebrew/bin/node','tools/verify_tilt_core_cavity.js',str(angle_path)],capture_output=True,text=True);assert cp.returncode==0,cp.stderr
                print('CAVITY '+json.dumps(dict(step=step,target=target,closed_cells=ar['closed_cells'],cells=ar['cells'],closed=ar['chart_closed'],cpu=cpu())),flush=True)
                if ar['chart_closed']:return angle_path,json.load(open(angle_path))
                if ar['closed_cells']:
                    low,high=map(Q,ar['remaining_bounds']);narrow=json.load(open(inp));axis=3*target+2;narrow['center'][axis]=str((low+high)/2);narrow['radii'][axis]=str((high-low)/2)
                    runinp=Path('data',tag+'_narrow_input.json');runinp.write_text(json.dumps(narrow,indent=2))
                else:angle_path=None
        print('POLY_START '+json.dumps(dict(step=step,cpu=cpu())),flush=True)
        with Path('logs',tag+'.log').open('w') as f:
            penv=os.environ.copy();penv['CHART_CPU_BUDGET']=str(max(1,min(a.poly_cpu_limit,a.cpu_limit-cpu())))
            cp=subprocess.run([sys.executable,'tools/poly_chart.py','0','--input',str(runinp),'--tag',tag,'--near-pairs','--all-pairs','--bootstrap',str(a.poly_bootstrap),'--max_nodes',str(a.poly_node_limit)]+(['--contact-substitute'] if a.contact_substitute and contacts else [])+(['--wall-tilt-caps'] if a.wall_tilt_caps else []),stdout=f,stderr=subprocess.STDOUT,env=penv)
        assert cp.returncode==0;path=Path('data',tag+'.json');d=json.load(open(path))
        if not d['chart_closed'] and a.refine_cpu_limit and cpu()<a.cpu_limit and (not sub or not any(x['kind']=='open' for x in d['nodes'].values())):
            pv=verify_poly(path)
            cp=subprocess.run(['/opt/homebrew/bin/node','tools/verify_poly_chart.js',str(path)],capture_output=True,text=True);assert cp.returncode==0,cp.stderr
            budget=max(1,min(a.refine_cpu_limit,180 if sub else a.refine_cpu_limit,a.cpu_limit-cpu()));refined_tag=tag+'_refined'
            print('REFINE_START '+json.dumps(dict(step=step,cpu=cpu(),budget=budget)),flush=True)
            with Path('logs',refined_tag+'.log').open('w') as f:
                cp=subprocess.run([sys.executable,'tools/poly_refine.py',str(path),'--tag',refined_tag,'--budget',str(budget),'--max-nodes','10000','--max-depth',str(a.refine_max_depth),'--contract-targets','0','--angle-contracts',str(a.refine_angle_contracts)]+(['--options-first'] if a.refine_options_first else []),stdout=f,stderr=subprocess.STDOUT)
            assert cp.returncode==0;path=Path('data',refined_tag+'.json');d=json.load(open(path))
        if angle_path is not None and d['chart_closed']:
            ac=json.load(open(angle_path));combined={k:ac[k] for k in ['T','n','labels','center','radii']};combined.update(type='core_angle_poly_cover_v1',angle_certificate=str(angle_path),angle_certificate_sha256=sha(angle_path),polynomial_certificate=str(path),polynomial_certificate_sha256=sha(path),chart_closed=True,open_leaves=0,full_test_node_closed=False)
            if d.get('wall_contacts'):combined['wall_contacts']=d['wall_contacts']
            path=Path('data',tag+'_core_composed.json');path.write_text(json.dumps(combined,indent=2));d=combined
        return path,d
    def write_report(checkpoint=False):
        out=dict(type='tied_d4_projection_cover_v1',domains=str(dp),domains_sha256=sha(dp),pairs=str(pp),pairs_sha256=sha(pp),disk_pairs=disk_pairs,cards=cards,status='RUNNING' if checkpoint else status,checkpoint=checkpoint,unclosed=unclosed,steps=steps,whole_node_closed_python=not checkpoint and status=='CLOSED_EXACT_PYTHON',whole_node_verified_exact=False,cpu=cpu())
        dest=Path('data',a.tag+'.json');temp=Path('data',a.tag+'.checkpoint_write.json');temp.write_text(json.dumps(out,indent=2));temp.replace(dest)
        return out
    write_report(True)
    clauses=[]
    for ids in slots:
        clauses.append(' '.join(str(i+1) for i in ids)+' 0')
        clauses.extend(f'-{i+1} -{j+1} 0' for i in ids for j in ids if i<j)
    clauses.append(str(slots[0][0]+1)+' 0')
    for s in range(1,len(slots)):
        if origin[slots[s][0]][0]==origin[slots[s-1][0]][0]:
            clauses.extend(f'-{p+1} -{q+1} 0' for p in slots[s-1] for q in slots[s] if image_rank[origin[p][2]]>image_rank[origin[q][2]])
    clauses.extend(f'-{i+1} -{j+1} 0' for i,j in sorted(conflicts))
    clauses.extend(' '.join(str(-i-1) for i in ng)+' 0' for ng in nogoods)
    clauses.extend(' '.join(str(p+1) for group in ng for p in slots[same_slot[group[0]]] if p not in group)+' 0' for ng in group_nogoods)
    cnf=Path('state',a.tag+'_images.cnf');cnf.write_text(f'p cnf {len(raw)} {len(clauses)}\n'+'\n'.join(clauses)+'\n');solver=LocalSolver(cnf)
    for step in range(a.max_cards):
        if cpu()>a.cpu_limit:break
        code=solver.solve(5)
        if code==0:status='FINITE_SOLVER_UNKNOWN';break
        if code==20:
            asg,visited=find_assignment(slots,conflicts,nogoods,origin,group_nogoods=group_nogoods,image_rank=image_rank)
            assert asg is None;status='CLOSED_EXACT_PYTHON';break
        values=solver.values(len(raw));asg=[next(i for i in ids if values[i]>0) for ids in slots];visited=0
        assert asg[0]==slots[0][0] and all((min(p,q),max(p,q)) not in conflicts for k,p in enumerate(asg) for q in asg[:k]) and not any(set(ng).issubset(asg) for ng in nogoods) and not any(all(any(p in asg for p in group) for group in ng) for ng in group_nogoods)
        group_before=len(group_nogoods)
        proof=try_chain(raw,asg)
        if proof is not None:verify_record(raw,proof);kind='chain'
        else:
            proof=try_farkas(raw,asg);kind='joint'
            if proof is not None:verify_joint(raw,proof)
        if proof is None and a.poly_node_limit:
            trial=[i for i in asg if 2*(math.atan(float(raw[i][2][1]))-math.atan(float(raw[i][2][0])))<=math.radians(8)]
            attempts=[(trial,True),(asg,False)] if a.subset_first and 8<=len(trial)<len(asg) else [(asg,False)]
            for selected,sub in attempts:
                path,d=run_geometry(selected,step,sub)
                if d['chart_closed']:
                    card=admit_poly(path,selected);kind=card['kind'];proof=dict(poses=selected)
                    if kind=='poly_box_product':proof['groups']=card['groups']
                    break
        if proof is None:status='OPEN_PHYSICAL_IMAGE_ASSIGNMENT';unclosed=asg;break
        if kind not in ['poly','poly_box_product']:cards.append(dict(kind=kind,proof=proof));nogoods.append(proof['poses'])
        if kind=='poly_box_product':solver.add([' '.join(str(p+1) for group in ng for p in slots[same_slot[group[0]]] if p not in group)+' 0' for ng in group_nogoods[group_before:]])
        else:solver.add([' '.join(str(-i-1) for i in proof['poses'])+' 0'])
        steps.append(dict(step=step,assignment=asg,visited=visited,kind=kind,poses=proof['poses'],cpu=cpu()));print('STEP '+json.dumps(steps[-1]),flush=True);write_report(True)
    solver.close()
    out=write_report();print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['cards','steps','disk_pairs']}),flush=True)

if __name__=='__main__':main()
