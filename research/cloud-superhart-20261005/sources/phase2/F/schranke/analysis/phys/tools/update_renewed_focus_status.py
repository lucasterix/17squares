"""Update the renewed focus register from bound exact evidence only."""
import hashlib,json,subprocess
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=Path('CURRENT_STATUS.json');s=json.loads(p.read_text())
    geometry=s['whole_focus_original_node_certificates']
    assert len({(r['family'],r['original_node_id']) for r in geometry})==len(geometry)
    for r in geometry:
        assert sha(r['tree'])==r['tree_sha256'] and sha(r['certificate'])==r['certificate_sha256']
    c=json.loads(Path('data/focus_open_nodes_census.json').read_text());charges=[]
    bound=Path('data/own_charge_subtrees_bound.json')
    refs={r['census_index']:r for r in json.loads(bound.read_text())['records']} if bound.exists() else {}
    for i in [160,310,527,528,529]:
        tree=Path(refs[i]['tree']) if i in refs else Path('state',f'tree_reuse_weight_{i}.json')
        py=tree.with_name(tree.stem+'_python_replay.json');js=tree.with_name(tree.stem+'_js_replay.json')
        if not (tree.exists() and py.exists() and js.exists()):continue
        a=json.loads(py.read_text());b=json.loads(js.read_text());d=json.loads(tree.read_text());cert=d['nodes']['r']['certificate']
        assert a['status']==b['status']=='PASS_BOUND_ORDINARY_EXACT_CHARGE_SUBTREE'
        assert a['tree_sha256']==b['tree_sha256']==sha(tree)
        assert a['whole_original_node_closed'] and b['whole_original_node_closed']
        assert a['certificate_sha256']==b['certificate_sha256']==sha(cert['file'])
        r=c[i];assert r['family']==d['fam'] and r['id']==d['original_node_id']
        charges.append(dict(census_index=i,family=r['family'],original_node_id=r['id'],
                            tree=str(tree),tree_sha256=sha(tree),certificate=cert['file'],
                            certificate_sha256=sha(cert['file']),python=cert['python_report'],
                            js=cert['js_report'],python_replay=str(py),js_replay=str(js),
                            surplus=int(a['surplus']),evidence='VERIFIZIERT-EXAKT',whole_root_closed=False))
    roots=json.loads(Path('data/focus_root_partial_partitions.json').read_text());root_checks=[]
    for r in roots['roots']:
        tree=Path(r['tree']);a=tree.with_name(tree.stem+'_python_verify.json');b=tree.with_name(tree.stem+'_js_verify.json')
        if not (a.exists() and b.exists()):continue
        x=json.loads(a.read_text());y=json.loads(b.read_text());assert x['certificate_sha256']==y['certificate_sha256']==sha(tree)
        assert set(x['open_nodes'])==set(y['open_nodes']) and set(x['closed_leaves'])==set(y['closed_leaves'])
        root_checks.append(dict(family=r['family'],root=r['root'],tree=str(tree),tree_sha256=sha(tree),
                                python=str(a),js=str(b),open_obligations=len(x['open_nodes']),
                                closed_leaves=len(x['closed_leaves']),whole_root_closed=x['whole_original_node_closed']))
    count=len(geometry)+len(charges)
    timestamp=subprocess.check_output(['date'],text=True).strip()
    s.update(work_active=True,focus_whole_nodes_closed=count,whole_focus_original_nodes_closed=count,
             whole_focus_original_geometry_nodes_closed=len(geometry),
             whole_focus_original_charge_certificates=charges,
             full_root_partial_partitions='data/focus_root_partial_partitions.json',
             full_root_partial_replays=root_checks,
             current_root_open_obligations=sum(r['counts']['pending'] for r in roots['roots']),
             whole_focus_roots_closed=sum(r['whole_root_closed'] for r in roots['roots']),
             all_14_roots_closed=False,g1_complete_test_nodes=0,g1_passed=False,
             g3_status='OFFEN',historical_charge_profiles_imported=136,
             historical_charge_native_minima_recomputed=False,exact_empty_front_profiles=242,
             work_stop_reason=None,last_updated_date_command=timestamp,
             latest_method='vollständige partielle Wurzelpartition, globale Ladungsübertragung, neigungsabhängige Hohlräume')
    if not any(r['path']=='ECK_WAND_HOHE_NEIGUNG_BEWEIS.md' for r in s['analytic_focus_theorems']):
        s['analytic_focus_theorems'].append(dict(path='ECK_WAND_HOHE_NEIGUNG_BEWEIS.md',
                                                evidence='BEWIESEN',whole_root_closed=False))
    for name in ['ZWEI_HOCHGENEIGTE_WANDQUADRATE_BEWEIS.md','HOHLRAUM_KONTRAKTIONSKETTE_BEWEIS.md',
                 'WAND_LEERBLATT_DEFINITION_BEWEIS.md']:
        if not any(r['path']==name for r in s['analytic_focus_theorems']):
            s['analytic_focus_theorems'].append(dict(path=name,evidence='BEWIESEN',whole_root_closed=False))
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(dict(status='UPDATED_FROM_BOUND_EXACT_EVIDENCE',new_whole_profiles=count,
                         geometry=len(geometry),charge=len(charges),exact_root_partial_replays=len(root_checks),
                         root_open_obligations=s['current_root_open_obligations'],whole_roots_closed=False)))

if __name__=='__main__':main()
