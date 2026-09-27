#!/usr/bin/env python3
"""Tiny rational checks for an AUTHOR CANDIDATE, not its independent audit."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    s, d, gamma, e = F(3937,4000), F(3693,5000), F(1689,2500), F(172481,64000)
    C = e-s
    assert 0 < d < 1 < C and 2*gamma > 1
    # f'(w)=1-2 gamma w < 0 on w>=1, so f(w)<=1.
    qd, q1 = (C-d)**2, (C-1)**2+(1-d)**2
    assert qd == F(96778854649,102400000000)
    assert q1 == F(58728215929,102400000000)
    assert 1-max(qd,q1) == F(5621145351,102400000000) > 0
    path = ROOT/'research/master/si4-job-ledger-20260927/DEPENDENCY_LEDGER.json'
    prov = json.loads((HERE/'PROVENANCE.json').read_text())
    expected = next(x for x in prov['reused'] if x['path'] == str(path.relative_to(ROOT)))['sha256']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    ledger = json.loads(path.read_text())
    covered = lambda a: sum(t[1:] == '0e111e12' for t in a['target'].split()) >= 2
    hit = [a['target'] for a in ledger['assignments'] if covered(a)]
    before = {a['job'] for a in ledger['assignments']}
    after = {a['job'] for a in ledger['assignments'] if not covered(a)}
    removed = sorted(before-after)
    assert len(hit) == 70 and len(ledger['assignments'])-len(hit) == 2530
    assert removed == ['mpairs_04_0e111e12-0e111e12_'+sg for sg in ('mm','mp','pp')]
    result = {'status':'AUTHOR_CHECK_PASS_AUDIT_PENDING','Q_d':str(qd),'Q_1':str(q1),
              'strict_squared_distance_margin':str(1-max(qd,q1)),
              'targets_conditionally_covered':hit,'direct_jobs_conditionally_removed':removed,
              'other_assignments_unchanged':2530,'partial_single_inputs_retained':24,
              'conditional_dependency_count':219,'admitted':False,'bound_change':None}
    (HERE/'RECTANGLE_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
    print('AUTHOR CHECK PASS: exact endpoint inequalities; conditional 70-target rule replaces only 3 direct jobs. Audit pending.')


if __name__ == '__main__':
    main()
