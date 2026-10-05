"""Exakte Teilungsinventur; fremde Blattstatus sind keine übernommenen Beweise.

Eine fehlende Kindzeile wird aus der BEWIESENEN Teilungssemantik rekonstruiert
und bleibt OFFEN. Die Ausgabe deckt jede Zielwurzel geometrisch vollständig ab,
aber ist erst mit gültigen Zertifikaten für sämtliche Frontblätter geschlossen.
"""
import hashlib, json, os, sys, time
from pathlib import Path
from collections import Counter
S = Path(os.environ['S'])
sys.path[:0] = [str(S/'code'), str(S/'tools')]
import tbnb_certify as tc

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    start=time.process_time(); sources=[]; nodes={}; splits={}; conflicts=[]
    def put(fam,nid,cl,source,status=None):
        key=(fam,nid)
        if cl is None: return
        if key in nodes and tc.norm(nodes[key]['classes']) != tc.norm(cl):
            conflicts.append(dict(family=fam,id=nid,kind='class_mismatch',source=source)); return
        n=nodes.setdefault(key,dict(classes=cl,sources=[],statuses=[]))
        if source not in n['sources']: n['sources'].append(source)
        if status and status not in n['statuses']: n['statuses'].append(status)
    def split(fam,nid,cl,spl,source):
        key=(fam,nid)
        try: children=tc.split_children_tied(cl,spl)
        except Exception as e:
            conflicts.append(dict(family=fam,id=nid,kind='invalid_split',source=source,error=repr(e))); return
        signature=[tc.norm(c) for c in children]
        if key in splits and splits[key]['signature'] != signature:
            conflicts.append(dict(family=fam,id=nid,kind='alternative_split',source=source)); return
        splits[key]=dict(split=spl,children=children,signature=signature,source=source)
    roots={}
    for fam,dirname in [('f10_c4','fam_f10c4'),('f11_c3','fam_f11c3r1'),('f11_c3','fam_f11c3r2')]:
        directory=S/'../../D/d1-tied-g10/e2e'/dirname
        rp=directory/'root.json'; ep=directory/'events.jsonl'
        root=json.loads(rp.read_text()); roots[fam]=root
        assert sorted(tc.norm(c) for c in tc.corner_zone_cases(root['case_rule']))==sorted(tc.norm(c) for c in root['cases'])
        sources.extend([dict(path=str(rp),sha256=digest(rp)),dict(path=str(ep),sha256=digest(ep))])
        local={}; res={}
        for line in ep.read_text().splitlines():
            e=json.loads(line)
            if e['kind']=='node': local[e['node']['id']]=e['node']
            else: res[e['res']['id']]=e['res']
        for nid,nd in local.items():
            put(fam,nid,nd['classes'],str(ep),res.get(nid,{}).get('status'))
        for nid,r in res.items():
            if r['status']=='split': split(fam,nid,local[nid]['classes'],r['split'],str(ep))
    for p in sorted((S/'../schranke/state').glob('tree_*.json')):
        if not (p.name.startswith('tree_f10_c4_r.0') or p.name.startswith('tree_f11_c3_r.1') or p.name.startswith('tree_f11_c3_r.2')): continue
        d=json.loads(p.read_text()); fam=d['fam']; source=str(p)
        sources.append(dict(path=source,sha256=digest(p)))
        for nid,nd in d['nodes'].items():
            put(fam,nid,nd['classes'],source,nd['status'])
        for nid,nd in d['nodes'].items():
            if nd['status']=='split': split(fam,nid,nd['classes'],nd['split'],source)
    # Existing exact certificates are not inferred from the source status.
    status=json.loads((S/'CURRENT_STATUS.json').read_text())
    exact={(d['family'],d['original_node_id']):d for d in status['whole_focus_original_node_certificates']}
    for d in status.get('additional_overlapping_or_already_closed_certificates',[]):
        exact[(d['family'],d['original_node_id'])]=d
    census=[]; report=[]; edges=[]
    for fam,rid in [('f10_c4','r.0'),('f11_c3','r.1'),('f11_c3','r.2')]:
        cl=roots[fam]['cases'][int(rid.split('.')[1])]
        put(fam,rid,cl,'root_case')
        stack=[rid]; front=[]; closed=[]; nsplits=0
        while stack:
            nid=stack.pop(); key=(fam,nid); n=nodes[key]
            if key in exact:
                d=exact[key]
                assert digest(S/d['certificate'])==d['certificate_sha256']
                # Detailed checker reports and geometry were checked in the
                # original batch; this inventory does not re-run them.
                closed.append(nid); continue
            if key not in splits:
                front.append(nid)
                census.append(dict(family=fam,id=nid,status='OPEN_UNVERIFIED_FRONT',classes=n['classes'],source_statuses=n['statuses'],sources=n['sources']))
                continue
            sp=splits[key]; valid=True
            for j,child in enumerate(sp['children']):
                cid=nid+'.'+str(j); ck=(fam,cid)
                if ck in nodes and tc.norm(nodes[ck]['classes'])!=tc.norm(child):
                    conflicts.append(dict(family=fam,id=cid,kind='split_child_mismatch',source=sp['source'])); valid=False
                elif ck not in nodes:
                    put(fam,cid,child,'reconstructed_exact_split_child','missing_source_result')
            if not valid:
                front.append(nid); census.append(dict(family=fam,id=nid,status='OPEN_CONFLICT',classes=n['classes'],source_statuses=n['statuses'],sources=n['sources'])); continue
            nsplits+=1; edges.append(dict(family=fam,id=nid,split=sp['split'],source=sp['source']))
            stack.extend(nid+'.'+str(j) for j in range(len(sp['children'])))
        report.append(dict(family=fam,root=rid,checked_splits=nsplits,front_leaves=len(front),exact_local_leaves=len(closed),source_status_counts=dict(Counter(st for nid in front for st in nodes[(fam,nid)]['statuses'])),root_closed=False))
    (S/'data/focus_complete_rest_front_census.json').write_text(json.dumps(census,indent=2)+'\n')
    out=dict(type='exact_split_rest_front_inventory_v1',evidence='BEWIESEN: Teilungskanten; OFFEN: nicht zertifizierte Blätter',roots=report,source_files=sources,conflicts=conflicts,checked_edges=edges,unique_nodes=len(nodes),cpu_seconds=time.process_time()-start,all_roots_closed=False)
    (S/'data/focus_complete_rest_front_inventory.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(roots=report,conflicts=len(conflicts),unique_nodes=len(nodes),cpu_seconds=out['cpu_seconds'])))

if __name__=='__main__': main()
