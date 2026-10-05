"""Version 3: honest handover of exact profiles and partial root partitions.

This checks hashes and existing exact reports. It performs no geometry search
or replay itself and makes no claim that any root is closed.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
S=Path(__file__).resolve().parent.parent
M=S/'data/focus_partial_handover_manifest.json'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((S/p).read_text())
def values(v):
    if isinstance(v,str):yield v
    elif isinstance(v,list):
        for x in v:yield from values(x)
    elif isinstance(v,dict):
        for x in v.values():yield from values(x)

def evidence():
    status=read('CURRENT_STATUS.json');geometry=status['whole_focus_original_node_certificates'];charges=status['whole_focus_original_charge_certificates']
    assert status['whole_focus_original_nodes_closed']==len(geometry)+len(charges)
    assert not status['g1_passed'] and not status['all_14_roots_closed']
    wanted={(r['family'],r['original_node_id']) for r in geometry};seen=set();packages=[]
    for item in status['focus_batch_reports']:
        d=read(item['batch']);digest=sha(S/item['batch']);assert digest==item['sha256']
        for language in ['python','js']:
            r=read(item[language]);assert r['status']=='PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH' and r['batch_sha256']==digest
            assert r['closed_original_nodes']==len(d['records']) and r['trees']==d['trees'] and not r['whole_root_closed']
            for rec,report in zip(d['records'],r['reports']):
                assert sha(S/rec['tree'])==rec['tree_sha256'] and sha(S/rec['certificate'])==rec['certificate_sha256']
                assert report['certificate_sha256']==rec['tree_sha256'] and report['whole_original_node_closed'] and not report['open_nodes']
                leaf=report['leaf_reports']['r'];assert leaf['certificate_sha256']==rec['certificate_sha256'] and leaf['whole_node_closed']
                assert sha(S/leaf['outer_cover'])==leaf['outer_cover_sha256']
                assert leaf['outer_report']['certificate_sha256']==leaf['outer_cover_sha256'] and leaf['outer_report']['whole_node_closed']
        for r in d['records']:
            if (r['family'],r['original_node_id']) in wanted:seen.add((r['family'],r['original_node_id']))
        packages.append(item)
    assert seen==wanted
    for rec in charges:
        tree=read(rec['tree']);binding=tree['nodes']['r']['certificate'];assert sha(S/rec['tree'])==rec['tree_sha256']
        p=read(rec['python']);j=read(rec['js']);assert p['status']==j['status']=='PASS'
        assert p['certificate_sha256']==rec['certificate_sha256']==sha(S/rec['certificate'])
        assert j['certificate_sha256']==sha(S/binding['js_input'])
        assert [x['gamma'] for x in p['classes']]==[int(x) for x in j['class_minima']]
        assert p['surplus']==int(j['surplus'])==rec['surplus']>0
        for key in ['python_report','js_report','js_input']:assert sha(S/binding[key])==binding[key+'_sha256']
        for key in ['python_replay','js_replay']:
            r=read(rec[key]);assert r['status']=='PASS_BOUND_ORDINARY_EXACT_CHARGE_SUBTREE' and r['tree_sha256']==rec['tree_sha256'] and r['whole_original_node_closed']
    roots=read('data/focus_root_partial_partitions.json');root_reports=[]
    assert len(roots['roots'])==3 and not roots['whole_roots_closed']
    for item in roots['roots']:
        digest=sha(S/item['tree']);assert digest==item['tree_sha256']
        names=[item['tree'].removesuffix('.json')+'_'+lang+'_verify.json' for lang in ['python','js']]
        reports=[read(n) for n in names]
        assert all(r['status']=='PASS_EXACT_PARTIAL_GEOMETRIC_SUBTREE' and r['certificate_sha256']==digest and not r['whole_original_node_closed'] for r in reports)
        assert set(reports[0]['open_nodes'])==set(reports[1]['open_nodes']) and set(reports[0]['closed_leaves'])==set(reports[1]['closed_leaves'])
        assert len(reports[0]['open_nodes'])==item['counts']['pending']
        root_reports.append(dict(item,reports=names))
    assert sum(r['counts']['pending'] for r in roots['roots'])==status['current_root_open_obligations']
    return dict(geometry=geometry,charge=charges,batches=packages,roots=root_reports,new_profiles=len(geometry)+len(charges),open_obligations=status['current_root_open_obligations'])

def produce():
    e=evidence();files={'RESULT.md','HANDOVER_FOKUS.md','CURRENT_STATUS.json','env.sh','env_analytic.sh'}
    for pattern in ['*_BEWEIS.md','tools/*.py','tools/*.js','tools/*.sh','code/*.py','code/*.js']:
        files.update(str(p.relative_to(S)) for p in S.glob(pattern) if p.is_file())
    files.update(['data/focus_root_partial_partitions.json','data/focus_complete_rest_front_inventory.json',
                  'data/front_empty_batch.json','data/front_empty_batch_python_verify.json','data/front_empty_batch_js_verify.json',
                  'data/imported_charge_subtrees_bound.json','data/own_charge_subtrees_bound.json',
                  'data/root_replay_controls.json','data/charge_receipt_controls.json','data/core_chain_controls.json',
                  'data/foreign_charge_cert_readonly_audit.json','data/c4_high_wall_capacity_front_audit.json',
                  'data/c4_filter_w10.json','data/c4_filter_w11.json','data/reuse_weight_529_derived_screen.json'])
    for b in e['batches']:files.update([b['batch'],b['python'],b['js']])
    for r in e['roots']:files.add(r['tree']);files.update(r['reports'])
    for r in e['charge']:files.update([r[k] for k in ['tree','certificate','python','js','python_replay','js_replay']])
    for p in S.glob('data/c4_*_run.json'):files.add(str(p.relative_to(S)))
    for pattern in ['data/c4_*_python_verify.json','data/c4_*_js_verify.json',
                    'data/core_chain_control*verify.json','data/reopt_global_529*json',
                    'data/wallcap_profile529*json','state/tree_wallcap_profile529*.json']:
        files.update(str(p.relative_to(S)) for p in S.glob(pattern))
    for p in S.glob('logs/reopt_global_529*.log'):files.add(str(p.relative_to(S)))
    for p in S.glob('data/renewed_cavity6*verify.json'):files.add(str(p.relative_to(S)))
    for p in S.glob('data/renewed_f11c3_529*json'):files.add(str(p.relative_to(S)))
    queue=list(files);seen=set()
    while queue:
        rel=queue.pop();p=S/rel
        if p.suffix!='.json' or rel=='CURRENT_STATUS.json' or rel.startswith('data/focus_sources/'):continue
        for value in values(json.loads(p.read_text())):
            if value in seen:continue
            seen.add(value)
            if len(value)>4096 or '\n' in value:continue
            if not (value.startswith(('data/','state/','tools/','code/','certs/',str(S)+'/')) or value.endswith(('.md','.sh'))):continue
            q=Path(value);q=q if q.is_absolute() else S/q
            try:own=str(q.resolve().relative_to(S))
            except ValueError:continue
            if q.is_file() and q!=M and own not in files:files.add(own);queue.append(own)
    entries=[dict(file=r,bytes=(S/r).stat().st_size,sha256=sha(S/r)) for r in sorted(files)]
    d=dict(type='focus_exact_profiles_partial_roots_handover_v3',date_command=subprocess.check_output(['date'],text=True).strip(),
           new_whole_original_profiles=e['new_profiles'],new_geometry_profiles=len(e['geometry']),new_charge_profiles=len(e['charge']),
           historical_charge_profiles=136,empty_front_profiles=242,original_g1_closed_test_nodes=0,
           whole_roots_closed=False,open_root_obligations=e['open_obligations'],evidence=e,files=entries,
           file_count=len(entries),total_bytes=sum(x['bytes'] for x in entries),
           mathematical_scope='exakte lokale ganze Profile und vollständige PARTIELLE Wurzelpartitionen; keine Wurzelschließung',
           hash_check_scope='Integrität und Bindung vorhandener Prüfberichte; kein frischer Geometriereplay',
           historical_native_minima_recomputed=False,server_required_for_replay=False,search_solver_required_for_replay=False)
    M.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n');return verify()

def verify():
    d=json.loads(M.read_text());assert d['type']=='focus_exact_profiles_partial_roots_handover_v3' and not d['whole_roots_closed']
    for r in d['files']:
        p=(S/r['file']).resolve();assert p.is_relative_to(S) and p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['file']
    e=evidence();assert e==d['evidence'] and d['new_whole_original_profiles']==e['new_profiles']
    out=dict(status='PASS_FOCUS_V3_HASHES_AND_BOUND_REPORTS',manifest_sha256=sha(M),new_whole_profiles=e['new_profiles'],
             open_root_obligations=e['open_obligations'],files=d['file_count'],bytes=d['total_bytes'],
             whole_roots_closed=False,fresh_geometry_replay_performed=False)
    (S/'data/focus_partial_handover_manifest_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--verify',action='store_true');a=ap.parse_args();print(json.dumps(verify() if a.verify else produce()))
