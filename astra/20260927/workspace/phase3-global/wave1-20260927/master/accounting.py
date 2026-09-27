#!/usr/bin/env python3
if not __debug__: raise RuntimeError('Assertions required')
import collections,itertools,json,time
from pathlib import Path
from pilot_quarter import ROOT,check_cert,import_valid,enc,write,manifest,digest
out=ROOT/'run_quarter'; m=json.loads((out/'metrics.json').read_text()); rows=[json.loads(l) for l in (out/'paired.jsonl').read_text().splitlines()]
training=[json.loads(l) for l in (out/'training.jsonl').read_text().splitlines()]
report={}
for arm in ('baseline','reuse'):
 t=time.process_time(); w=time.perf_counter()
 ma=json.loads((out/'manifest.json').read_text()); assert ma==manifest(); assert digest(ma)==m['manifest_hash']
 keys={r[arm]['cert'] for r in rows if r[arm]['status']=='CLOSED'}
 if arm=='reuse': keys.update(r['cert'] for r in training if r['status']=='CLOSED')
 certs={}
 for key in sorted(keys):
  c=json.loads((out/'certs'/f'{key}.json').read_text()); assert digest(c)==key; check_cert(c); certs[key]=c
 for i,r in enumerate(rows):
  assert r['tiles']==ma['test'][i]; q=r[arm]
  if q['status']=='CLOSED':
   if q['method']=='IMPORT': import_valid(certs[q['cert']],r['tiles'])
   else: assert certs[q['cert']]['tiles']==r['tiles']
 cpu=time.process_time()-t; wall=time.perf_counter()-w
 groups=collections.defaultdict(list)
 for r in rows: groups[tuple(x%36 for x in r['tiles'])].append(r[arm]['status'])
 assert len(groups)==6 and all(len(v)==1024 for v in groups.values())
 commonbytes=sum((ROOT/p).stat().st_size for p in ('vendor/cegar.py','vendor/check_proof.py','pilot_quarter.py','TASK_QUARTER.md'))+(out/'manifest.json').stat().st_size
 report[arm]=dict(replay_cpu_s=cpu,replay_wall_s=wall,unique_required_certificates=len(keys),
  measured_end_to_end_cpu_s=m[arm+'_total_cpu_s']+cpu,
  artifact_bytes=commonbytes+sum((out/'certs'/f'{k}.json').stat().st_size for k in keys)+sum(len(enc(dict(tiles=r['tiles'],result=r[arm])))+1 for r in rows)+((out/'training.jsonl').stat().st_size if arm=='reuse' else 0),
  full_free_angle_tile_patterns_closed=sum(all(x=='CLOSED' for x in v) for v in groups.values()),
  per_tile_pattern={str(k):dict(collections.Counter(v)) for k,v in groups.items()})
report['import_vs_baseline']=dict(collections.Counter((r['baseline'].get('proof_root','') or r['baseline']['status']) for r in rows if r['reuse'].get('method')=='IMPORT'))
report['training_effective_support']=dict(collections.Counter(str(r.get('effective_support')) for r in training if r['status']=='CLOSED'))
report['counts_note']='Support count is proof-mentioned vertices, not proof of minimality. FEAS is relaxation feasibility only.'
report['end_to_end_note']='Generation + oracle/certification + training/import for reuse + separately measured required-proof replay. Source/interpreter import overhead belongs to total_process but is not apportioned; pair diagnostics separately reported.'
report['actual_all_run_bytes']=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())
report['primary_finite_domain_closed_fraction']={arm:m[arm]['closed']/6144 for arm in ('baseline','reuse')}
report['global_17_square_coverage_fraction']=None
write(ROOT/'accounting.json',report); print(json.dumps(report,indent=2))
