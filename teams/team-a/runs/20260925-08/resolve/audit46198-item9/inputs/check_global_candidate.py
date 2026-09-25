"""Validate new certificate coverage/data and selected independent exact rows.

This checks complete recorded output from the changed-container JS sweep.
It independently replays selected rows, NOT a second complete sweep.
"""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import hashlib
import importlib.util
import json
import random

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
KERNEL=ROOT/'research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py'
spec=importlib.util.spec_from_file_location('independent_sweep',KERNEL)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
file=BASE/'candidate_46198.json'
sha=hashlib.sha256(file.read_bytes()).hexdigest()
assert sha=='55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056'
data=mod.load_cert(file);c=data[1];A=data[5];L=data[4]
assert L/A==F(23099,5000)
cursor=F(0);min_clearance=None
for entry in c['entries']:
    a,b,t,B,C,S,R,H=mod.row_params(entry,L,A)
    assert a==cursor and 0<=a<b<1 and a<=t<=b and 0<B<A
    margin=mod.containment_ok(a,b,B,C,S,R,A)/(R*(1+b*b))
    assert margin>F(99,10**14)
    if min_clearance is None or margin<min_clearance:min_clearance=margin
    cursor=b
assert cursor*cursor+2*cursor>1
rows={};hist=Counter();ranges=[]
for path in sorted((BASE/'global_gate').glob('range-*.json')):
    if '.run.' in path.name:continue
    r=json.loads(path.read_text());assert r['certificate_sha256']==sha
    assert r['complete'] is True and r['status']=='PASS_EXACT_MOVABLE_SUPPORT_SCAN'
    assert r['range']==r['requested_range'];lo,hi=r['range'];ranges.append((lo,hi))
    assert [x['row'] for x in r['rows']]==list(range(lo,hi))
    assert r['escape_rows']==[]
    assert sum(x['slabs'] for x in r['rows'])==r['center_slabs']
    assert Counter(x['minimum_units'] for x in r['rows'])==Counter({int(k):v for k,v in r['histogram'].items()})
    for row in r['rows']:
        assert row['row'] not in rows
        rows[row['row']]=row;hist[row['minimum_units']]+=1
assert sorted(rows)==list(range(len(c['entries'])))==list(range(7853))
Gamma=min(r['minimum_units'] for r in rows.values())
assert Gamma==1000020517 and 17*Gamma-c['budget_units']==1921433
run=json.loads((BASE/'global_gate/RUN.json').read_text())
assert run['certificate_sha256']==sha
assert all(r['exit_code']==0 and r['timeout'] is False for r in run['runs'])
selected=[]
for k in [0,1948,1962,2474,6237,6512,7852]:
    r=mod.check_row(k,data,random.Random(2570+k),nspot=2)
    assert r['min_units']==rows[k]['minimum_units']
    assert r['argmin_verified'] and r['witness_agree'] and r['witness_fail_locate']==0
    selected.append(r);print('independent row',k,r['min_units'],flush=True)
out=dict(status='COMPLETE_PRIMARY_CANDIDATE_PLUS_SELECTED_INDEPENDENT_REPLAYS',
         mathematical_admission='non-author audit and complete independent sweep pending',
         candidate_bound='23099/5000',certificate_sha256=sha,
         rows=7853,complete_primary_ranges=ranges,minimum_units=Gamma,
         budget_units=c['budget_units'],counting_surplus_units=17*Gamma-c['budget_units'],
         containment_clearance_lower_bound=str(min_clearance),
         independent_kernel_sha256=hashlib.sha256(KERNEL.read_bytes()).hexdigest(),
         independent_full_sweep=False,independent_selected_rows=selected,
         known_old_accepted_bound='461300/99853',
         increase=str(F(23099,5000)-F(461300,99853)))
(BASE/'GLOBAL_CANDIDATE_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['status'],out['increase'])
