"""Vollständige Wurzelpartition mit exakt bezeichneten offenen Verpflichtungen.

Es werden ausschließlich geprüfte lokale Ausschlüsse und gewöhnliche Leerblätter
geschlossen. Fremde Float-Status und ungeprüfte Berichte bleiben pending.
"""
import argparse,json,hashlib,os,sys
from pathlib import Path
sys.path[:0]=[str(Path(os.environ['S'])/'code'),str(Path(os.environ['S'])/'tools')]
import tbnb_certify as tc
from front_empty_profiles import witness
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--suffix',default='partial');args=ap.parse_args()
    inventory=json.loads(Path('data/focus_complete_rest_front_inventory.json').read_text());assert not inventory['conflicts']
    edges={(x['family'],x['id']):x for x in inventory['checked_edges']}
    status=json.loads(Path('CURRENT_STATUS.json').read_text());exact={}
    for x in status['whole_focus_original_node_certificates']+status.get('additional_overlapping_or_already_closed_certificates',[]):exact[(x['family'],x['original_node_id'])]=x
    for tag in ['renewed_geometry_97','renewed_geometry_109','renewed_geometry_110','renewed_geometry_176']:
        b=Path('data',tag+'_batch.json');py=b.with_name(b.stem+'_python_verify.json');js=b.with_name(b.stem+'_js_verify.json')
        if not (b.exists() and py.exists() and js.exists()):continue
        try:p=json.loads(py.read_text());j=json.loads(js.read_text())
        except ValueError:continue
        if p['status']==j['status']=='PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH' and p['batch_sha256']==j['batch_sha256']==sha(b):
            for x in json.loads(b.read_text())['records']:exact[(x['family'],x['original_node_id'])]=x
    charge={}
    imported=Path('data/imported_charge_subtrees_bound.json')
    if not imported.exists():imported=Path('data/imported_charge_subtrees.json')
    if imported.exists():
        for r in json.loads(imported.read_text())['records']:
            assert sha(r['tree'])==r['tree_sha256'];charge[(r['family'],r['original_node_id'])]=r['tree']
    own_bound=Path('data/own_charge_subtrees_bound.json')
    if own_bound.exists():
        for r in json.loads(own_bound.read_text())['records']:
            assert sha(r['tree'])==r['tree_sha256'];charge[(r['family'],r['original_node_id'])]=r['tree']
    for i in [160,310,527,528]:
        p=Path('state',f'tree_reuse_weight_{i}.json')
        if p.exists() and p.with_name(p.stem+'_python_replay.json').exists() and p.with_name(p.stem+'_js_replay.json').exists():
            d=json.loads(p.read_text());charge.setdefault((d['fam'],d['original_node_id']),str(p))
    cache={}
    def source_classes(path,nid):
        if path not in cache:
            if path.endswith('.jsonl'):
                ns={}
                for line in Path(path).read_text().splitlines():
                    d=json.loads(line)
                    if d['kind']=='node':ns[d['node']['id']]=d['node']
                cache[path]=ns
            else:cache[path]=json.loads(Path(path).read_text())['nodes']
        return cache[path][nid]['classes']
    summaries=[]
    for fam,rid,dirname in [('f10_c4','r.0','fam_f10c4'),('f11_c3','r.1','fam_f11c3r1'),('f11_c3','r.2','fam_f11c3r2')]:
        root_path=Path('../../D/d1-tied-g10/e2e',dirname,'root.json');root=json.loads(root_path.read_text());index=int(rid.split('.')[1]);classes=root['cases'][index]
        assert sorted(tc.norm(c) for c in tc.corner_zone_cases(root['case_rule']))==sorted(tc.norm(c) for c in root['cases'])
        snapshot=Path('data/focus_sources',f'root_{fam}_{rid}.json');snapshot.write_bytes(root_path.read_bytes())
        nodes={};results={};counts={'split':0,'empty':0,'geometry':0,'charge':0,'pending':0}
        def visit(full,cl):
            local='r'+full[len(rid):];key=(fam,full);node=dict(id=local,classes=cl,original_node_id=full)
            nodes[local]=node
            empty=next((dict(class_index=k,**witness(c)) for k,c in enumerate(cl) if witness(c) is not None),None)
            if empty is not None:node.update(status='empty',wall_empty_proof=empty);results[local]=dict(id=local,status='empty');counts['empty']+=1;return
            if key in exact:
                x=exact[key];assert sha(x['certificate'])==x['certificate_sha256'];tree=json.loads(Path(x['tree']).read_text());assert tc.norm(tree['nodes']['r']['classes'])==tc.norm(cl)
                node.update(status='closed_exact_geom',certificate=dict(file=x['certificate'],sha256=x['certificate_sha256']));results[local]=dict(id=local,status='excluded_geom');counts['geometry']+=1;return
            if key in charge:
                file=charge[key];d=json.loads(Path(file).read_text());assert tc.norm(d['nodes']['r']['classes'])==tc.norm(cl)
                node.update(status='excluded_lp',verified_subtree=dict(file=file,sha256=sha(file)));results[local]=dict(id=local,status='excluded_lp');counts['charge']+=1;return
            if key not in edges:node['status']='pending';counts['pending']+=1;return
            edge=edges[key];parent=source_classes(edge['source'],full);assert tc.norm(parent)==tc.norm(cl)
            node.update(classes=parent,status='split',split=edge['split'])
            children=tc.split_children_tied(parent,edge['split']);node['children']=[local+'.'+str(j) for j in range(len(children))]
            results[local]=dict(id=local,status='split',split=edge['split']);counts['split']+=1
            for j,c in enumerate(children):visit(full+'.'+str(j),json.loads(json.dumps(c,default=str)))
        visit(rid,classes)
        leaves,opened=tc.replay(dict(classes=classes),nodes,results,partial=True);assert len(opened)==counts['pending']
        tree=dict(type='tied_partial_subtree_v1',fam=fam,root='r',original_node_id=rid,original_source=str(root_path),original_source_snapshot=str(snapshot),original_source_sha256=sha(snapshot),original_source_kind='root_case',original_root_case_index=index,nodes=nodes,whole_original_node_closed=not opened,construction_inventory='data/focus_complete_rest_front_inventory.json',construction_inventory_sha256=sha('data/focus_complete_rest_front_inventory.json'))
        path=Path('state',f'tree_focus_root_{fam}_{rid}_{args.suffix}.json');path.write_text(json.dumps(tree,indent=2)+'\n');summaries.append(dict(family=fam,root=rid,tree=str(path),tree_sha256=sha(path),counts=counts,whole_root_closed=not opened,structure_replay='tbnb_certify.replay PASS; Blattprüfungen gesondert'))
    report=dict(type='bound_full_root_partial_partition_v1',roots=summaries,whole_roots_closed=all(x['whole_root_closed'] for x in summaries));Path('data/focus_root_partial_partitions.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
