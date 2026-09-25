#!/usr/bin/env python3
"""audit46198: necessary-condition check of the new primary per-row minima.

In container-centred coordinates the translated site system is IDENTICAL to the
EXT461 one (audit_checks.py item 1), and every row's centre square grows from
[-H_old,H_old]^2 to [-H_old-s,H_old+s]^2, s = 4447/10^9 (item 5).  Hence the
exact row minimum can only DECREASE:  new_min(k) <= old_min(k)  for every k.
A violation would prove that the changed-container scan did not cover the old
domain.  This is a falsification test only, not a proof of any row value.

Inputs: frozen new primary outputs (git show a0672b0:research/master/
global-geometry-20260925/global_gate/range-*.json) and the admitted EXT461
independent full-sweep records (git show a0672b0:research/master/
progress-review-20260924/records/ext461-full{A,B}.jsonl.gz), saved to DIR.
Replay: python3 monotone_check.py DIR
"""
import gzip, json, sys
from collections import Counter
D = sys.argv[1].rstrip('/') + '/'
new = {}
for f in ('range-0-3926.json', 'range-3926-7853.json'):
    r = json.load(open(D + 'gg/' + f))
    assert r['certificate_sha256'].startswith('55bd4599') and r['parent_side'] == '99853/100000'
    for x in r['rows']:
        assert x['row'] not in new
        new[x['row']] = x['minimum_units']
old = {}
for f in ('ext461-fullA.jsonl.gz', 'ext461-fullB.jsonl.gz'):
    for line in gzip.open(D + f, 'rt'):
        x = json.loads(line)
        assert x['sha256'] == '0288aaac680131aa'
        assert x['row'] not in old
        old[x['row']] = x['min_units']
assert sorted(new) == sorted(old) == list(range(7853))
viol = [k for k in new if new[k] > old[k]]
dec = [k for k in new if new[k] < old[k]]
out = {'rows': 7853, 'violations_new_gt_old': viol, 'rows_decreased': len(dec),
       'first_decreased': dec[:12], 'max_decrease': max(old[k] - new[k] for k in dec) if dec else 0,
       'new_min': min(new.values()), 'old_min': min(old.values()),
       'argmin_new': sorted(k for k in new if new[k] == min(new.values())),
       'argmin_old': sorted(k for k in old if old[k] == min(old.values())),
       'rows_below_1000020517_new': [k for k in new if new[k] < 1000020517]}
print(json.dumps(out))
print('MONOTONE_PASS' if not viol else 'MONOTONE_FAIL')
