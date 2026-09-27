from pathlib import Path
from collections import Counter,defaultdict
import json,time,hashlib
P=Path(__file__).resolve().parent;M=P/'master';t0=time.process_time();w0=time.monotonic()
r=json.loads((M/'run_quarter/metrics.json').read_text());a=json.loads((M/'accounting.json').read_text());agg=json.loads((M/'metrics.json').read_text());ir=json.loads((M/'INDEPENDENT_REPLAY.json').read_text());manifest=json.loads((M/'run_quarter/manifest.json').read_text())
rows=[json.loads(x) for x in (M/'run_quarter/paired.jsonl').read_text().splitlines()];train=[json.loads(x) for x in (M/'run_quarter/training.jsonl').read_text().splitlines()]
assert len(rows)==6144 and len(train)==5120
assert all(x['index']==i and x['tiles']==manifest['test'][i] for i,x in enumerate(rows))
assert all(x['index']==i and x['tiles']==manifest['train'][i] for i,x in enumerate(train))
assert manifest['train_nodes']==manifest['test_nodes']==256
results={}
for arm in ['baseline','reuse']:
 counts=Counter(x[arm]['status'] for x in rows);cpu=sum(x[arm].get('cpu_s',0) for x in rows)
 assert dict(counts)==r[arm]['statuses'];assert abs(cpu-r[arm]['cpu_s'])<1e-7
 assert not any(x[arm]['status'] in ['UNKNOWN_BUDGET','ERROR','CERT_REJECTED'] for x in rows)
 keys={x[arm]['cert'] for x in rows if x[arm]['status']=='CLOSED'}
 if arm=='reuse':keys.update(x['cert'] for x in train if x['status']=='CLOSED')
 assert len(keys)==a[arm]['unique_required_certificates']
 groups=defaultdict(Counter)
 for x in rows:groups[tuple(z%36 for z in x['tiles'])][x[arm]['status']]+=1
 assert len(groups)==6 and all(sum(v.values())==1024 for v in groups.values())
 results[arm]={'counts':dict(counts),'cpu_rows':cpu,'proofs':len(keys),'full_patterns_closed':sum(v.get('CLOSED',0)==1024 for v in groups.values())}
extra=[x for x in rows if x['reuse']['status']=='CLOSED' and x['baseline']['status']!='CLOSED'];lost=[x for x in rows if x['baseline']['status']=='CLOSED' and x['reuse']['status']!='CLOSED']
assert len(extra)==960 and not lost and all(x['baseline']['status']=='UNK' for x in extra)
assert all(x['reuse']['method']=='IMPORT' for x in extra)
base_pre=r['generation']['cpu_s']+r['baseline']['cpu_s'];new_pre=r['generation']['cpu_s']+r['training']['cpu_s']+r['import_validation']['cpu_s']+r['reuse']['cpu_s']
over=r['total_process']['cpu_s']-sum(r[k]['cpu_s'] for k in ['generation','training','import_validation','baseline','reuse','full_independent_replay'])
pair=json.loads((M/'pair_diagnostic/summary.json').read_text())['cpu_s']
base=base_pre+a['baseline']['replay_cpu_s']+over;new=new_pre+a['reuse']['replay_cpu_s']+over+pair
assert abs(base-agg['conservative_comparison']['baseline_cpu_s'])<1e-7 and abs(new-agg['conservative_comparison']['reuse_cpu_s'])<1e-7
paths=['run_quarter/metrics.json','run_quarter/paired.jsonl','run_quarter/training.jsonl','run_quarter/manifest.json','accounting.json','accounting.py','metrics.json','INDEPENDENT_REPLAY.json','TASK_QUARTER.md','pilot_quarter.py','pair_diagnostic/summary.json']
out={'audit_scope':'statistical/accounting review only; no oracle or proof recomputation','status':'PASS_SCOPED_LOCAL_COMPARISON_NOT_GLOBAL_SPEEDUP','arms':results,'extra_closed':len(extra),'lost_closed':len(lost),'extra_baseline_statuses':dict(Counter(x['baseline']['status'] for x in extra)),'pre_final_replay':{'baseline_cpu_s':base_pre,'reuse_cpu_s':new_pre,'reduction_fraction':1-new_pre/base_pre},'conservative':{'baseline_cpu_s':base,'reuse_cpu_s':new,'factor':base/new,'reduction_fraction':1-new/base},'unapportioned_main_cpu_s':over,'training_charged_cpu_s':r['training']['cpu_s'],'import_validation_charged_cpu_s':r['import_validation']['cpu_s'],'phase_recorded_cpu_s_excluding_parent_replay':agg['recorded_total_cpu_s'],'parent_independent_replay_cpu_s':ir['cpu_s'],'combined_measured_cpu_s':agg['recorded_total_cpu_s']+ir['cpu_s'],'excluded_costs':['early interpreter/checker imports before instrumented timers','small authoring/export commands','human/agent development and mathematical review time'],'server_gate':'NO: partial local five-square corner family, all six free-angle parent patterns unresolved; no 17-square root coverage or U endpoint','source_sha256':{x:hashlib.sha256((M/x).read_bytes()).hexdigest() for x in paths},'audit_cpu_s':time.process_time()-t0,'audit_wall_s':time.monotonic()-w0}
(P/'MASTER_COST_INDEPENDENT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ['status','extra_closed','conservative','combined_measured_cpu_s','audit_cpu_s','audit_wall_s']}))
