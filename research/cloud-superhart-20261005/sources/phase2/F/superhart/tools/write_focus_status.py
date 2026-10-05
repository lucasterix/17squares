"""Status aus bereits getrennt geprüften ganzen Original-Teilbäumen."""
import json,hashlib,subprocess
from pathlib import Path
batches=['data/focus_f11c3_generic33_batch.json','data/focus_f11c3_generic41_batch.json','data/focus_f10c4_generic0b_compressed_batch.json','data/focus_f11c3_general50_complete_batch.json']
s=json.loads(Path('CURRENT_STATUS.json').read_text());records=[]
for p in batches:
    d=json.loads(Path(p).read_text());h=hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for suffix in ['python','js']:
        v=json.loads(Path(p.replace('.json','_'+suffix+'_verify.json')).read_text());assert v['status']=='PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH' and v['batch_sha256']==h and v['closed_original_nodes']==len(d['records'])
    records += [dict(r,evidence='VERIFIZIERT-EXAKT',whole_root_closed=False) for r in d['records']]
assert len({(r['family'],r['original_node_id']) for r in records})==len(records)
s.update(whole_focus_original_node_certificates=records,whole_focus_original_nodes_closed=len(records),focus_whole_nodes_closed=len(records),focus_latest_cover_status='FOUR_EXACT_PROFILES_CLOSED_TWENTY_ORIGINAL_FRONT_NODES',latest_method='Analytische Rahmen-Normalformen einschließlich gemischter Aufwärtsachsen, freie Achtertaschen und exakte Kopien-Bijektion')
s['latest_focus_progress'].update(closed_original_focus_nodes=len(records),roots_closed=False,whole_profile_batches=batches,method=s['latest_method'])
proofs=['WAND_NEIGUNGS_KAPAZITAET_BEWEIS.md','QUADRANTEN_PAAR_NORMALFORM_BEWEIS.md','RAHMEN_QUADRANTEN_UND_WANDWINKEL_BEWEIS.md','GEMISCHTE_AUFWAERTSACHSE_BEWEIS.md','KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md']
for p in proofs:
    if p not in s['focus_normalform_proofs']:s['focus_normalform_proofs'].append(p)
s['analytic_focus_theorems'] += [dict(path=p,evidence='BEWIESEN',whole_root_closed=False) for p in proofs if p not in [r['path'] for r in s['analytic_focus_theorems']]]
aux='data/focus_f11c3_contained_ancestors_batch.json';d=json.loads(Path(aux).read_text());h=hashlib.sha256(Path(aux).read_bytes()).hexdigest()
for suffix in ['python','js']:
    v=json.loads(Path(aux.replace('.json','_'+suffix+'_verify.json')).read_text());assert v['status']=='PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH' and v['batch_sha256']==h and v['closed_original_nodes']==len(d['records'])
census=json.loads(Path(d['source_census']).read_text());assert hashlib.sha256(Path(d['source_census']).read_bytes()).hexdigest()==d['source_census_sha256']
s['additional_overlapping_or_already_closed_certificates']=[dict(r,evidence='VERIFIZIERT-EXAKT',source_status=census[r['census_index']]['status'],counted_as_new_front_node=False,whole_root_closed=False) for r in d['records']]
s['focus_batch_reports']=[dict(batch=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest(),python=p.replace('.json','_python_verify.json'),js=p.replace('.json','_js_verify.json')) for p in batches+[aux]]
s.update(last_updated_date_command=subprocess.check_output(['date'],text=True).strip(),all_14_roots_closed=False,g1_complete_test_nodes=0,g1_passed=False,g3_status='OFFEN',work_active=False,work_stop_reason='Zugewiesenes Wanduhrbudget ausgeschöpft; vollständiger Wurzelausschluss nicht erreicht.')
s['focus_normalform_endpoint_status']='FOUR_EXACT_FULL_PROFILE_COVERS_ROOTS_OPEN'
s['focus_pocket8_pending']['historical_record']=True
s['focus_pocket8_pending']['superseded_by_whole_node_batches']=batches
Path('CURRENT_STATUS.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(exact_original_focus_nodes=len(records),families={f:sum(r['family']==f for r in records) for f in ['f11_c3','f10_c4']},roots_closed=False,g1=0)))
