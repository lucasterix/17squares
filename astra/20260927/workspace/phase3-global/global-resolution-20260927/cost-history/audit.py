#!/usr/bin/env python3
"""Read-only historical input snapshot and exact budget/cardinality arithmetic. No solver calls."""
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import hashlib,json,math
OUT=Path(__file__).resolve().parent
R=OUT.parents[2]
ORIG=Path('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2')
paths=['GLOBALPROGRAMM.md','PLAN.md','PLAN_v1.md','PLAN_v2.md']
for d in ['G/g6-engine-bounds','G/g8-occupancy-tiling','G/g9-charge-bundles','G/g10-local-tables','G/g11-chain2d','N/n2-cegar-arch']:
 paths.extend(d+'/'+f for f in ['RESULT.md','STATE.md'])
paths.extend(['N/n2-cegar-arch/DESIGN.md','N/n4-portfolio/STATE.md','N/n4-portfolio/results/tables.md','N/n4-portfolio/results/ladder_table.md','N/n4-portfolio/results/summary.json','N/n4-portfolio/cc/E1_s12_d11_cvc5p64/run_p1_summary.json','N/n4-portfolio/cc/E1_s12_d11_face128/run_p1_summary.json','N/n5-gs-classmaster/STATE.md','N/n5-gs-classmaster/out/cal462_D3.json','N/n5-gp-pbladder/STATE.md','N/n5-gp-pbladder/logs/queue.log'])
for d in ['le1-arch','le2-m2b','le3a-types','le3b-types','le4-atlas-exact','le5a-e1-angular','le5b-e1-outside','le6-cluster-cuts','le7-transit']:
 paths.append('E/'+d+'/STATE.md')
paths.extend(['E/le4-atlas-exact/RESULT.md','E/le5b-e1-outside/RESULT_draft.md','E/le5b-e1-outside/data/summary.json','E/le7-transit/RESULT_draft.md','E/le1-arch/runs/prod.log','E/le1-arch/runs/prod.time','E/le3b-types/runs/job3.log'])
newpaths=['AGENTS.md','phase3-global/ARBEITSPLAN.md','phase3-global/STATE.md','phase3-global/reviews/STATE_INTAKE.md','phase3-global/wave1-20260927/SYNTHESE.md','phase3-global/wave1-20260927/WAVE_RESULT.json','phase3-global/wave1-20260927/master/metrics.json','phase3-global/wave1-20260927/master/run_quarter/metrics.json','phase3-global/wave1-20260927/GLOBAL_D4.json','phase3-global/wave1-20260927/minimizer/RESULT.md','phase3-global/wave1-20260927/endgame/RESULT.md','experiments/kleddamag-466001-full/theorem.json','reports/E1_WINKELFORTSETZUNG_SCOPE.md','reports/E1_WINKELFORTSETZUNG_REPLAY.md']
newpaths.extend('phase3-global/global-resolution-20260927/cluster-barrier/'+name for name in ['TASK.md','FAMILY.json','PRODUCTION.json','INDEPENDENT_CHECK.json','INDEPENDENT_REVIEW.md'])
records=[]
for category,root,names in [('original',ORIG,paths),('astra',R,newpaths)]:
 for name in names:
  p=root/name
  if not p.exists(): raise FileNotFoundError(p)
  before=p.stat(); b=p.read_bytes(); after=p.stat()
  dest=OUT/'sources'/category/name; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(b)
  records.append(dict(category=category,path=str(p),snapshot=str(dest.relative_to(OUT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mtime_utc=datetime.fromtimestamp(after.st_mtime,timezone.utc).isoformat(),stable_during_read=before.st_mtime_ns==after.st_mtime_ns and before.st_size==after.st_size))
(OUT/'SOURCES.json').write_text(json.dumps(dict(captured_utc=datetime.now(timezone.utc).isoformat(),atomic_global_snapshot=False,files=records),indent=2)+'\n')

library=math.comb(36,3)*4**3+math.comb(36,4)*4**4
roots=math.comb(36,17)*4**17
assert library==15536640 and roots==147703866897884774400
costs={'G6_Burns_one_profile_reported_probabilistic_lower_scenario':F(13*365*24),'G6_E1_one_profile_reported_probabilistic_lower_scenario':F(95*365*24),'G6_S007_one_profile_reported_probabilistic_lower_scenario':F(950*365*24),'N2_rounded_historical_model_NOT_bound':F(3*10**10),'N2_exact_product_assumptions_NOT_bound':F(84_000_000)*400_000_000_000*F(3,10**6)/3600}
rows=[]
for weeks in (2,6,12):
 for efficiency in (F(1),F(3,4),F(1,2),F(1,4)):
  capacity=80*weeks*7*24*efficiency
  rows.append(dict(weeks=weeks,cores=80,efficiency=str(efficiency),reference_core_speed_ratio=1,usable_cpu_hours=str(capacity),
   max_allin_seconds_per_library_cell=str(capacity*3600/library),
   ratios_conditional={key:str(cost/capacity) for key,cost in costs.items()}))
q=json.loads((R/'phase3-global/wave1-20260927/master/run_quarter/metrics.json').read_text())
observed=F(str(q['training']['cpu_s']+q['import_validation']['cpu_s']))/5120
sens=[]
for c in [observed,F(1,100),F(1,10),F(1),F(10),F(60)]:
 sens.append(dict(allin_seconds_per_cell=str(c),total_cpu_hours=str(library*c/3600),note='conditional arithmetic, not global cost forecast'))
amdahl=[]
for serial in (F(0),F(1,1000),F(1,100),F(5,100),F(1,10)):
 speedup=1/(serial+(1-serial)/80)
 amdahl.append(dict(serial_fraction=str(serial),ideal_speedup=str(speedup),effective_efficiency=str(speedup/80)))
result=dict(kind='EXACT_ARITHMETIC_CONDITIONAL_SCENARIOS_NOT_GLOBAL_COST_BOUND',week_hours=168,year_days=365,
 core_speed_note='Capacities are reference-core hours only when target cores equal measured Mac-core throughput; multiply by measured speed ratio. Efficiency choices are sensitivity assumptions, not measurements.',
 finite_counts=dict(tile_angle_root_states=roots,triples=math.comb(36,3)*4**3,quadruples=math.comb(36,4)*4**4,all_triple_quadruple_cells=library),
 budget_rows=rows,conditional_cost_hours={k:str(v) for k,v in costs.items()},library_cost_sensitivity=sens,amdahl_sensitivity=amdahl,
 measured_local_training_plus_import_cpu_s=q['training']['cpu_s']+q['import_validation']['cpu_s'],
 caveat='Full library does not imply master UNSAT, exact global cost upper bound, termination near U, or valid transport from T=4.67 to U. Sampled minimum depth is not a universal tree-depth lower bound. Knuth means are not deterministic runtime bounds.')
result['isolated_cluster_obstruction']=dict(status='INDEPENDENT_EXACT_PASS',four_subsets=2380,only_isolated_partial_packing_nogoods=True,all_short_global_nogoods_blocked=False,source='sources/astra/phase3-global/global-resolution-20260927/cluster-barrier/INDEPENDENT_CHECK.json',consequence='Full 3/4 library cannot alone finish even this one coarse 17-assignment; budget arithmetic is only component work.')
(OUT/'BUDGET.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(sources=len(records),source_bytes=sum(x['bytes'] for x in records),counts=result['finite_counts'],budgets=[(r['weeks'],r['efficiency'],r['usable_cpu_hours']) for r in rows]),indent=2))
