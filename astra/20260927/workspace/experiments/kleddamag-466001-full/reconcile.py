#!/usr/bin/env python3
"""Reconcile the complete replacement Python pass and uninterrupted JavaScript pass.
The producer's original coordinator has an intentional partial-Python interruption;
that partial result is excluded entirely. See PYTHON_RESTART.json.
"""
if not __debug__:
 raise SystemExit("Run without -O/-OO; certificate assertions are mandatory.")
from pathlib import Path
from fractions import Fraction
import json,hashlib,datetime
p=Path(__file__).resolve().parent
cert=p.parents[1]/'research/public-kleddamag/bounds/4.66001/certificate.json'
raw=cert.read_bytes();c=json.loads(raw);digest=hashlib.sha256(raw).hexdigest()
assert digest=='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5'
assert Fraction(c['L'])/Fraction(c['A'])==Fraction(466001,100000)
assert Fraction(c['normalized_target'])==Fraction(466001,100000)
py=json.loads((p/'python-parallel3.json').read_text());js=json.loads((p/'node-0.json').read_text())
assert py['status']=='PASS_COMPLETE_EXACT_GLOBAL_THRESHOLD_COVER'
assert js['status']=='PASS_INDEPENDENT_GLOBAL_THRESHOLD_CERTIFICATE'
assert py['certificate_sha256']==js['certificate_sha256']==digest
assert not py['failed_intervals'];assert len(c['entries'])==2168
for receipt in (py,js):
 assert [x['interval'] for x in receipt['rows']]==list(range(2168))
 assert int(receipt['budget_units'])==c['budget_units']==17000402008
 assert all(int(x['minimum_units'])>=c['minimum_units'] for x in receipt['rows'])
for a,b in zip(py['rows'],js['rows']):
 assert int(a['minimum_units'])==int(b['minimum_units']) and int(a['cells'])==int(b['cells'])
gamma=min(int(x['minimum_units']) for x in py['rows']);assert gamma==1000026844
surplus=17*gamma-c['budget_units'];assert surplus==54340>0
controls=json.loads((p.parent/'kleddamag-466001-controls/controls.json').read_text())
assert controls['status']=='PASS_RULE_BUDGET_SWEEP_AND_NEGATIVE_CONTROLS'
assert controls['certificate_sha256']==digest
assert len(controls['negative_controls'])==8
assert all(x['node_exit']!=0 and x['python_rejection'] for x in controls['negative_controls'])
result={'status':'PASS_COMPLETE_SEVENTEEN_SQUARE_EXCLUSION','target':'466001/100000','side_bound':'s(17)>466001/100000','certificate_sha256':digest,'source_commit':'57519bb74085157cb7047ae94c599bce4a006430','intervals':2168,'matching_minima_and_cell_counts':2168,'budget_units':c['budget_units'],'minimum_units':gamma,'surplus':surplus,'negative_controls':8,'rule_patterns':len(controls['patterns']),'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python_receipt':'python-parallel3.json','node_receipt':'node-0.json','partial_pass_excluded':'The initial single-worker Python pass was intentionally replaced for throughput; original coordinator failure is operational, not a certificate result. See PYTHON_RESTART.json.','evidence_scope':'Fresh complete replay of author-provided independent implementations plus separate analytic review. Not Lean verification or external human peer review.'}
(p/'theorem.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
