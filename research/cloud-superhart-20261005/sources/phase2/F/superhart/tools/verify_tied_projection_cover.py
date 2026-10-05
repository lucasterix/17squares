"""Exakter Klassen-/D4-/Kartenreplay ohne SAT und ohne Erzeugerimport.

Python enumeriert Kopien der Reihe nach; JS verwendet getrennt MRV-Propagation.
Alle Geometriekarten werden frisch geprüft. Alte Prüfquittungen genügen nicht.
"""
import argparse, copy, hashlib, json, time
from fractions import Fraction as Q
from pathlib import Path
from wall_height_pairs import exact as pair_exact
from rational_direction_chain import verify_record as chain_verify
from joint_projection_farkas import verify_record as joint_verify
from verify_geometry import verify as poly_verify

T=Q('4675530093604551/1000000000000000'); H=Q(20711,50000)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def h(t): return (1-t*t+2*t)/(2*(1+t*t))

def transform(box,g):
    assert type(g) is int and 0<=g<8
    points=[]
    for x0 in box[0]:
        for y0 in box[1]:
            x,y=x0,y0
            for _ in range(g%4): x,y=T-y,x
            if g>=4: x,y=y,x
            points.append((x,y))
    lo,hi=box[2]
    return [[min(p[i] for p in points),max(p[i] for p in points)] for i in range(2)]+([[-hi,-lo]] if g>=4 else [[lo,hi]])

def reconstruct(src,d):
    assert src['type']=='tied_d4_projection_domains_v1' and Q(src['T'])==T
    assert sum(c['n'] for c in src['classes'])==17
    keep=src['keep']; assert keep and len(set(keep))==len(keep)
    sp=d.get('source_snapshot',src['source']); assert sha(sp)==src['source_sha256']
    original=src.get('original_classes',src['classes'])
    assert json.loads(Path(sp).read_text())['nodes'][src['node_id']]['classes']==original
    effective=copy.deepcopy(original); seen=set()
    for rec in src.get('normalizations',[]):
        k=rec['class_index']; assert type(k) is int and 0<=k<len(effective) and k not in seen; seen.add(k)
        assert rec['new_k1']==1020 and rec['sha256']=='2474c72e48853345e3b7d722c7b23b9e33f8b4851c8d26b63c30ebd42e603883' and sha(rec['certificate'])==rec['sha256']
        c=effective[k]; b=list(map(Q,c['box']))
        assert c['k0']==0 and c['k1']>1020 and c['k1']==rec['original_k1']
        assert 0<=b[0]<=Q(1,2)<=b[1]<=Q(4,5) and 0<=b[2]<=Q(1,2)<=b[3]<=Q(4,5)
        from corner_straighten_cert import verify
        verify(rec['certificate']); c['k1']=1020
    seen=set()
    for rec in src.get('wall_tightenings',[]):
        k=rec['class_index']; assert type(k) is int and 0<=k<len(effective) and k not in seen; seen.add(k)
        c=effective[k]; b=list(map(Q,c['box'])); lo=Q(c['k0'],6000); hi=min(Q(c['k1'],6000),H)
        m=min(h(lo),h(hi)); out=[max(b[0],m),min(b[1],T-m),max(b[2],m),min(b[3],T-m)]
        assert c['box']==rec['original_box'] and Q(rec['minimum_height'])==m and list(map(str,out))==rec['new_box']
        c['box']=list(map(str,out))
    contact_classes=set()
    for rec in src.get('contact_normalizations',[]):
        k=rec['class_index']; assert type(k) is int and 0<=k<len(effective) and k not in contact_classes; contact_classes.add(k)
        c=effective[k]; b=list(map(Q,c['box'])); o=list(map(Q,original[k]['box']))
        assert c['k0']==0 and c['k1']<=1020 and o[0]==o[2] and o[1]==o[3] and 0<=o[0]<=Q(1,2)<=o[1]<=Q(4,5)
        assert rec['contact_sha256']=='c60b72c30b1540de11efbc2bc2b13db53ead2bfffd191c91bed880e67e6ed480' and rec['roll_sha256']=='e6d39a74832589348a2ac97340ee6e458b2b6d6a1464997a5bcd8f13c9d3dc8e'
        from corner_contact_cert import verify as contact_verify
        from corner_good_roll_cert import verify as roll_verify
        assert sha(rec['contact_certificate'])==rec['contact_sha256'] and sha(rec['roll_certificate'])==rec['roll_sha256']
        contact_verify(rec['contact_certificate']); roll_verify(rec['roll_certificate'])
        out=[b[0],b[1],b[2],min(b[3],h(Q(c['k1'],6000)))]
        assert c['box']==rec['original_box'] and list(map(str,out))==rec['new_box']; c['box']=list(map(str,out))
    assert effective==src['classes']
    raw=[]; slots=[]; origin=[]; contacts=[]
    for k in keep:
        assert type(k) is int and 0<=k<len(effective)
        c=effective[k]; assert type(c['n']) is int and c['n']>0
        assert all(type(c[v]) is int for v in ['k0','k1']) and 0<=c['k0']<c['k1']<=2486 and c.get('signs',[1])==[1]
        b=list(map(Q,c['box'])); assert len(b)==4 and b[0]<=b[1] and b[2]<=b[3] and all(0<=v<=T for v in b)
        box=[b[:2],b[2:], [Q(c['k0'],6000),min(Q(c['k1'],6000),H)]]
        for rank in range(c['n']):
            ids=[]
            for g in range(8):
                ids.append(len(raw)); raw.append(transform(box,g)); origin.append([k,rank,g])
                if k not in contact_classes: contacts.append(None); continue
                axis,m,kappa=1,Q(0),1
                for _ in range(g%4):
                    if axis==0: axis=1
                    else: axis,m,kappa=0,T-m,-kappa
                if g>=4: axis=1-axis
                contacts.append(dict(axis=axis,m=str(m),kappa=kappa,sigma=1 if g<4 else -1))
            slots.append(ids)
    assert [[[str(v) for v in a] for a in b] for b in raw]==src['pose_outer_bounds'] and slots==src['slots'] and origin==src['pose_origin']
    if 'pose_contacts' in src: assert contacts==src['pose_contacts']
    else: assert not contact_classes
    return raw,slots,origin,contacts

def enumerate_choices(slots,origin,conflicts,nogoods,groups,image_rank,limit,indexed=True):
    """Gleiche vollständige DFS, mit optional indexierter Karten-Auswertung.

    Jede Produktzeile gehört genau einer Kopie; unterschiedliche Zeilen
    gehören verschiedenen Kopien. Darum kann pro Zeile höchstens ein Treffer
    ausgewählt sein. Die Zahl getroffener Zeilen ersetzt exakt die Konjunktion.
    """
    selected=[];chosen=set();visits=0
    pose_slot={p:s for s,ids in enumerate(slots) for p in ids}
    products=[[{p} for p in ng] for ng in nogoods]+groups
    incidence=[[] for _ in range(max(pose_slot)+1)];needs=[]
    for k,product in enumerate(products):
        assert product and all(group for group in product)
        row_slots=[{pose_slot[p] for p in group} for group in product]
        assert all(len(x)==1 for x in row_slots) and len({next(iter(x)) for x in row_slots})==len(row_slots)
        needs.append(len(product))
        for group in product:
            for p in group:incidence[p].append(k)
    hits=[0]*len(products)
    def dfs(s):
        nonlocal visits
        visits+=1
        if visits>limit:raise TimeoutError('vollständige Enumeration überschreitet explizites Limit')
        if s==len(slots):return selected.copy()
        for p in ([slots[0][0]] if s==0 else slots[s]):
            if s and origin[p][0]==origin[selected[-1]][0] and image_rank[origin[p][2]]<image_rank[origin[selected[-1]][2]]:continue
            if any((min(p,q),max(p,q)) in conflicts for q in selected):continue
            selected.append(p);chosen.add(p)
            if indexed:
                excluded=False
                for k in incidence[p]:
                    hits[k]+=1
                    excluded|=hits[k]==needs[k]
            else:excluded=any(g<=chosen for g in nogoods) or any(all(g&chosen for g in product) for product in groups)
            answer=None if excluded else dfs(s+1)
            if indexed:
                for k in incidence[p]:hits[k]-=1
            selected.pop();chosen.remove(p)
            if answer is not None:return answer
        return None
    return dfs(0),visits

def verify(path,limit=100000000):
    start=time.process_time(); content=Path(path).read_bytes(); cover_sha=hashlib.sha256(content).hexdigest(); d=json.loads(content)
    assert d['type']=='tied_d4_projection_cover_v1' and sha(d['domains'])==d['domains_sha256'] and sha(d['pairs'])==d['pairs_sha256']
    src=json.loads(Path(d['domains']).read_text()); raw,slots,origin,contacts=reconstruct(src,d)
    pose_slot={p:s for s,ids in enumerate(slots) for p in ids}; conflicts=set()
    pair=json.loads(Path(d['pairs']).read_text())
    assert pair['type']=='unit_wall_tensor_pair_conflicts_v1' and Q(pair['T'])==T and pair['domains']==d['domains'] and pair['domains_sha256']==d['domains_sha256']
    for rec in pair['pairs']:
        i,j=rec['pair']; assert type(i) is int and type(j) is int and 0<=i<j<len(raw) and (i,j) not in conflicts
        assert [r['option'] for r in rec['directions']]==list(range(8))
        assert pair_exact(raw[i],raw[j],[[r['vertex']]+r['bound_modes'] for r in rec['directions']])==rec['directions']; conflicts.add((i,j))
    for i,j in d.get('disk_pairs',[]):
        assert type(i) is int and type(j) is int and 0<=i<j<len(raw)
        dx=max(abs(raw[i][0][0]-raw[j][0][1]),abs(raw[i][0][1]-raw[j][0][0])); dy=max(abs(raw[i][1][0]-raw[j][1][1]),abs(raw[i][1][1]-raw[j][1][0]))
        assert dx*dx+dy*dy<1; conflicts.add((i,j))
    nogoods=[]; groups=[]; checked={}
    for card in d['cards']:
        kind=card['kind']
        if kind in ['chain','joint']:
            (chain_verify if kind=='chain' else joint_verify)(raw,card['proof']); nogoods.append(set(card['proof']['poses'])); continue
        assert kind in ['poly','poly_box_product','poly_d4_box_product']
        poses=card['poses']; assert len(set(poses))==len(poses) and all(type(i) is int and 0<=i<len(raw) for i in poses) and len({pose_slot[i] for i in poses})==len(poses)
        assert sha(card['path'])==card['sha256']; p=json.loads(Path(card['path']).read_text())
        assert not p.get('class_pose_cover') and p['chart_closed'] and p['open_leaves']==0 and p['n']==len(poses) and p['labels']==list(range(len(poses)))
        windows=[[[Q(p['center'][3*s+k])-Q(p['radii'][3*s+k]),Q(p['center'][3*s+k])+Q(p['radii'][3*s+k])] for k in range(3)] for s in range(p['n'])]
        if kind=='poly_d4_box_product':
            assert type(card['g']) is int and 0<card['g']<8 and not p.get('wall_contacts'); windows=[transform(b,card['g']) for b in windows]
        def contains(s,i): return all(windows[s][k][0]<=raw[i][k][0]<=raw[i][k][1]<=windows[s][k][1] for k in range(3))
        assert all(contains(s,i) for s,i in enumerate(poses))
        if p.get('wall_contacts'):
            assert p['wall_contacts']==[dict(square=s,**contacts[i]) for s,i in enumerate(poses) if contacts[i] is not None]
        if kind in ['poly_box_product','poly_d4_box_product']:
            assert not p.get('wall_contacts') and len(card['groups'])==len(poses)
            for s,g in enumerate(card['groups']):
                assert g and len(set(g))==len(g) and all(type(i) is int and i in pose_slot and pose_slot[i]==pose_slot[poses[s]] and contains(s,i) for i in g)
            groups.append([set(g) for g in card['groups']])
        else: nogoods.append(set(poses))
        if card['sha256'] not in checked: checked[card['sha256']]=poly_verify(card['path'])
        r=checked[card['sha256']]; assert r['certificate_sha256']==card['sha256'] and r['chart_closed'] and r['open_leaves']==0
    order=src.get('copy_order',list(range(8))); assert len(order)==8 and order[0]==0 and all(type(v) is int for v in order) and set(order)==set(range(8)); image_rank={g:order.index(g) for g in range(8)}
    open_assignment,visits=enumerate_choices(slots,origin,conflicts,nogoods,groups,image_rank,limit,indexed=True)
    closed=open_assignment is None
    assert not d.get('whole_node_closed_python') or closed,'falsche Ganzknotenbehauptung'
    out=dict(status='PASS_EXACT_'+('CLOSED' if closed else 'PARTIAL')+'_TIED_D4_PROJECTION_COVER',certificate_sha256=cover_sha,node_id=src['node_id'],classes=len(src['classes']),kept_squares=len(slots),cards=len(d['cards']),geometry_files=len(checked),enumeration_nodes=visits,open_assignment=open_assignment,whole_node_closed=closed,whole_root_closed=False,cpu=time.process_time()-start)
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)); return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('certificate'); ap.add_argument('--enumeration-limit',type=int,default=100000000); args=ap.parse_args()
    print(json.dumps(verify(args.certificate,args.enumeration_limit)))
