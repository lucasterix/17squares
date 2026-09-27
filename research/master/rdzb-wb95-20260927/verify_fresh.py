"""Reconcile fresh WB95 execution, immutable inputs, and complete closed roots.
No geometric leaf is recomputed. The numerical proof relies on the bound
fresh execution of the audited exact certifier, not on this metadata check alone.
"""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,resource
resource.setrlimit(resource.RLIMIT_CPU,(10,11))
r=Path(__file__).resolve().parent
s=json.loads((r/'run/SUMMARY.json').read_text())
assert s['status']=='ALL_FOUR_BINS_PASS' and s['completed_roots']==s['fresh_root_calls']==2048
assert s['resume_used'] is False and s['modified_input_rejection'] is True
assert 0<s['cpu_seconds']<s['CPU_LIMIT']==900 and 0<s['elapsed_seconds']<s['WALL_LIMIT']==1080
assert (r/'RUN.err').read_bytes()==b''
for x in s['source_inputs']:
 b=(r/x['local']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
assert hashlib.sha256((r/'run_fresh.py').read_bytes()).hexdigest()==s['runner_sha256']
records=(r/'run/ROOTS.jsonl').read_bytes();expected=(r/'run/EXPECTED.json').read_bytes()
assert hashlib.sha256(records).hexdigest()==s['root_records_sha256']
assert hashlib.sha256(expected).hexdigest()==s['expected_roots_sha256']
rows=[json.loads(x) for x in records.splitlines()];want=json.loads(expected)
assert len(rows)==len(want)==2048
bins=[['0','6'],['6','8'],['8','9'],['9','19/2']]
S=F(3937,4000);O=F(34457,40000);rad=S/32
out=[]
for bi,bnd in enumerate(bins):
 part=rows[512*bi:512*(bi+1)]
 assert len({tuple(x['id']) for x in part})==512
 u0=F(part[0]['geometry'][0]);u8=F(part[-1]['geometry'][1]);du=(u8-u0)/8
 assert F(0)<=u0<u8<F(1,2)
 low=0;minv=None
 for off,x in enumerate(part):
  i,j,k=x['id'];assert 0<=i<8 and 0<=j<8 and 0<=k<8
  assert off==(i*8+j)*8+k
  assert x['root_index']==512*bi+off and x['bin_index']==bi and x['bin_degrees']==bnd
  vals=list(map(F,x['geometry']))
  assert vals==[u0+k*du,u0+(k+1)*du,O+rad*(2*i+1),O+rad*(2*j+1),rad]
  assert {key:x[key] for key in want[x['root_index']]}==want[x['root_index']]
  z=x['result'];assert z['status']=='PASS' and z['leaves']>0 and z['nodes']>=z['leaves'] and not z['fails']
  val=F(z['worst']);assert val>=F(447,500)
  low+=z['leaves'];minv=val if minv is None else min(minv,val)
 assert (low,str(minv))==(s['bins'][bi]['leaves'],s['bins'][bi]['minimum'])
 out.append({'degrees':bnd,'roots':512,'leaves':low,'minimum':str(minv),'positive_slack':str(minv-F(447,500))})
assert sum(x['leaves'] for x in out)==s['leaves']==96371
assert 9*(1-F(447,500))==F(477,500) and F(17)-F(477,500)-16==F(23,500)
print(json.dumps({'status':'PASS','roots':2048,'leaves':96371,'closed_centre_tiling_checked':True,
 'endpoint_enclosures':'Inherited audited atan comparison and fresh executed chunks; no float assertion used',
 'input_code_bindings':True,'fresh_replay_cpu_seconds':s['cpu_seconds'],'fresh_replay_elapsed_seconds':s['elapsed_seconds'],
 'bins':out,'total_deficit':'477/500','contradiction_surplus':'23/500','global_scalar_bound_changed':False},indent=2))
