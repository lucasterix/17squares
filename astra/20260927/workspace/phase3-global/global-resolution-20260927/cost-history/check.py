#!/usr/bin/env python3
if not __debug__: raise RuntimeError('Assertions required')
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,math,time
O=Path(__file__).resolve().parent;t=time.process_time()
s=json.loads((O/'SOURCES.json').read_text()); b=json.loads((O/'BUDGET.json').read_text())
for r in s['files']:
 data=(O/r['snapshot']).read_bytes(); assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']; assert r['stable_during_read']
def choose(n,k):
 r=1
 for j in range(1,k+1): r=r*(n-j+1)//j
 return r
lib=sum(choose(36,k)*4**k for k in (3,4)); assert lib==b['finite_counts']['all_triple_quadruple_cells']
assert choose(36,17)*4**17==b['finite_counts']['tile_angle_root_states']
for r in b['budget_rows']:
 c=F(r['usable_cpu_hours']); expected=sum(24 for _ in range(r['weeks']*7))*80*F(r['efficiency']); assert c==expected
 assert F(r['max_allin_seconds_per_library_cell'])*lib==c*3600
 for key,ratio in r['ratios_conditional'].items(): assert F(ratio)*c==F(b['conditional_cost_hours'][key])
for r in b['library_cost_sensitivity']: assert F(r['total_cpu_hours'])*3600==lib*F(r['allin_seconds_per_cell'])
for r in b['amdahl_sensitivity']:
 f=F(r['serial_fraction']); speed=F(r['ideal_speedup']); assert speed*(80*f+1-f)==80
out=dict(status='PASS_SOURCE_HASHES_AND_EXACT_BUDGET_ARITHMETIC',sources=len(s['files']),budget_rows=len(b['budget_rows']),library_cells=lib,cpu_s=time.process_time()-t,global_runtime_upper_bound_certified=False)
(O/'CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
