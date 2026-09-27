"""Reconcile reviewed results and hashes; does not replace proof replay."""
from pathlib import Path
import json,hashlib,datetime
P=Path(__file__).resolve().parent
def read(p):return json.loads((P/p).read_text())
def need(x,msg):
    if not x:raise ValueError(msg)
checked=[]
for f in sorted(P.rglob('*.json')):
    if '__pycache__' in f.parts or f.name in ('WAVE_RESULT.json','ROOT_CHECK.json','MANIFEST.json'):continue
    obj=json.loads(f.read_text())
    if not isinstance(obj,dict) or 'sources' not in obj:continue
    ss=obj['sources'];rows=ss if isinstance(ss,list) else list(ss.values())
    if isinstance(ss,dict):
        rows=[{'path':k,'sha256':v} if isinstance(v,str) else v for k,v in ss.items()]
    for x in rows:
        if not isinstance(x,dict) or not all(k in x for k in ('path','sha256')):continue
        source=Path(x['path'])
        if not source.is_absolute():source=f.parent/source
        need(source.exists(),f'Missing source {source}')
        need(hashlib.sha256(source.read_bytes()).hexdigest()==x['sha256'],f'Source mismatch in {f}: {source}')
        checked.append({'receipt':str(f.relative_to(P)),'source':str(source)})
arc=read('arc-merge/PRODUCTION.json');audit=read('arc-merge/INDEPENDENT_CHECK.json');rt=read('arc-merge/REPLAY_TIMING.json')
ref=read('refinement/PRODUCTION.json');ra=read('refinement/INDEPENDENT_CHECK.json');top=read('topology/RESULT.json');phys=read('physical-filter/metrics.json')
need(audit['ok'] and audit['complete'] and audit['same_domains'],'Arc audit failed')
need(ra['ok'] and ra['complete'],'Refinement audit failed')
ac={x['id'] for x in arc['rows'] if x['merged']['status']=='EMPTY'}
bc={x['id'] for x in arc['rows'] if x['baseline']['status']=='EMPTY'}
rc={x['id'] for x in ref['results'] if x['closed']}
need(len(ac)==22 and len(bc)==4 and bc<=ac and len(rc)==7 and not ac&rc,'Closure disagreement')
need(len(ac|rc)==29 and ra['closed_roots']==7 and ra['empty_leaves_verified']==158,'Refinement totals disagree')
cases=read('joint-geometry/FAMILY.json');remain=[c['id'] for c in cases if c['id'] not in ac|rc]
need(remain==['transit360_wide','basin0_primary','basin1_primary','coarse17_full_classes'],'Unexpected residual family')
need(top['max_core_vertices']==44 and top['max_core_edges']==84 and top['chain_oriented_nonempty']==46,'Topology metadata mismatch')
# Root recomputation of the independent body's-budget polynomial bound.
v=[1]+[0]*17
for _ in range(84):v=[sum(v[k-j]*[1,2,4,8,16,16][j] for j in range(min(5,k)+1)) for k in range(18)]
need(str(sum(v))==read('topology/ENUMERATION_BOUNDS.json')['sum_word_assignments_at_most_17_bodies_84_edges'],'Word budget count mismatch')
b=arc['baseline']['cpu_s']+rt['arms']['baseline']['cpu_s'];m=arc['merged']['cpu_s']+rt['arms']['merged']['cpu_s']
cost=m+ref['cpu_s']+ra['cpu_s']
result={
 'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'user_target_reached':False,'global_optimum':'OPEN','global_lower_bound':'466001/100000','global_lower_bound_strict':True,
 'global_bound_improved':False,'weeks_to_months_route_certified':False,'global_compute_reduction':None,'server_go':False,
 'lean_or_publication_started':False,
 'topology':{'reviewed':True,'biconnected':True,'max_core_vertices':44,'max_core_edges':84,'max_chain_bodies':5,'nonempty_oriented_chain_words':46,'with_empty':47,'global_type_count':None,'excluded_families':['pure_W_chain','no_branch_body_exactly_one_branch_contact'],'word_budget_upper_bound':str(sum(v)),'word_budget_upper_bound_is_actual_type_count':False},
 'paired_geometry':{'domains':33,'primary_domains':32,'coarse_domains':1,'baseline_primary_closed':4,'merged_primary_closed':22,'new_closed':18,'lost_closed':0,'baseline_cpu_solver_first_and_second_check':b,'merged_cpu_solver_first_and_second_check':m,'measured_cpu_reduction_fraction':1-m/b,'cpu_reduction_without_second_check':1-arc['merged']['cpu_s']/arc['baseline']['cpu_s'],'baseline_inner_nodes':arc['baseline']['inner_nodes'],'merged_inner_nodes':arc['merged']['inner_nodes'],'global_extrapolation_allowed':False},
 'refinement':{'roots':11,'additional_complete_primary_boxes':7,'final_primary_boxes_closed':29,'production_cpu_s':ref['cpu_s'],'independent_check_cpu_s':ra['cpu_s'],'verified_empty_leaves':158,'open_partial_leaves':500,'cumulative_new_path_cpu_s':cost,'remaining_original_domains':remain,'global_coverage':False,'primary_L':'467553/100000','coarse_L':'187/40'},
 'negative_results':{'physical_rows_before':3449,'physical_rows_after':2793,'physical_filter_new_primary_closures':0,'affine_filter_new_primary_closures':0,'shared_angle_forced_piece_new_closures':0},
 'timing_scope':'Instrumented process CPU; per-arm times omit imports/shared parsing. Cumulative new path excludes baseline and research development costs; no global budget.',
 'key_receipts':['topology/INDEPENDENT_REVIEW.md','topology/INDEPENDENT_SOURCES.json','topology/ENUMERATION_BUDGET_AUDIT.md','arc-merge/INDEPENDENT_CHECK.json','refinement/INDEPENDENT_CHECK.json','review/REVIEW.md']}
(P/'WAVE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
(P/'ROOT_CHECK.json').write_text(json.dumps({'ok':True,'hash_bindings_checked':len(checked),'final_primary_closures':len(ac|rc),'remaining_original_domains':remain,'word_budget_recomputed':True,'checked':checked,'scope':'Receipt/hash/set/count reconciliation, not an additional proof replay'},indent=2)+'\n')
print(json.dumps({'ok':True,'hash_bindings_checked':len(checked),'primary_closed':29,'paired_cpu_reduction_percent':100*(1-m/b),'new_path_cpu_s':cost},indent=2))
