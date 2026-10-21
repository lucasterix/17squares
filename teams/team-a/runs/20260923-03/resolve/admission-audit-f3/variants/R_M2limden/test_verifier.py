"""Admission controls, exact reference comparison and CLI failure behavior."""
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import verify_rational_packing as v

HERE = Path(__file__).resolve().parent


def grid():
    return {'L':'5', 'squares':[{'x':str(F(2*(i%5)+1, 2)),
             'y':str(F(2*(i//5)+1, 2)), 'cos':'1', 'sin':'0'} for i in range(17)]}


def main():
    control = json.loads((HERE/'control_packing_at_V.json').read_text())
    for candidate in (grid(), control):
        result = v.verify(candidate)
        assert result['geometry'] == 'PASS' and result['pairs_checked'] == 136
        assert result['comparison_to_reference_U'] == 'greater'
        assert not result['strict_improvement_over_reference']
    # The grid includes exact wall contacts and pair contacts.
    assert v.verify(grid())['minimum_wall_margin'] == '0'
    transformed = copy.deepcopy(control)
    for q in transformed['squares']:
        q['cos'], q['sin'] = str(-F(q['sin'])), q['cos']
    assert v.verify(transformed)['geometry'] == 'PASS'
    reflected = copy.deepcopy(control)
    for q in reflected['squares']:
        q['x'] = str(F(control['L'])-F(q['x']))
        q['cos'] = str(-F(q['cos']))
    assert v.verify(reflected)['geometry'] == 'PASS'
    bad = grid()
    bad['squares'][1]['x'] = str(F(3, 2)-F(1, 10**30))
    assert v.verify(bad)['reason'] == 'interior overlap'
    bad = grid()
    bad['squares'][0]['x'] = str(F(1, 2)-F(1, 10**30))
    assert v.verify(bad)['reason'] == 'wall violation'
    bad = grid(); bad['squares'][1] = bad['squares'][0]
    assert v.verify(bad)['geometry'] == 'FAIL'
    for mutate in (lambda d: d.update(L='0'),
                   lambda d: d.update(squares=d['squares'][:16]),
                   lambda d: d['squares'][0].update(cos='999/1000'),
                   lambda d: d.update(L=5.0),
                   lambda d: d.update(L=True),
                   lambda d: d.update(L='5/0')):
        bad = grid(); mutate(bad)
        try:
            v.verify(bad)
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError('Malformed certificate accepted.')
    seq = v.sturm([6, -7, 0, 1])  # roots -3, 1, 2
    assert v.variations(seq, F(-4))-v.variations(seq, F(3)) == 3
    assert v.variations(seq, F(-2))-v.variations(seq, F(0)) == 0
    assert v.variations(seq, F(0))-v.variations(seq, F(3, 2)) == 1
    assert v.compare_reference(F('4.67553009360455')) == 'less'
    assert v.compare_reference(F('4.67553009360456')) == 'greater'
    # CLI must never report an improvement for a valid but larger packing.
    with tempfile.TemporaryDirectory(prefix='packing-admission-test-') as tmp:
        p = Path(tmp)/'candidate.json'; p.write_text(json.dumps(grid()))
        cmd = [sys.executable, str(HERE/'verify_rational_packing.py'), str(p)]
        assert subprocess.run(cmd, capture_output=True, timeout=30).returncode == 0
        r = subprocess.run(cmd+['--require-improvement'], capture_output=True, timeout=30)
        assert r.returncode == 1
        p.write_text('{')
        assert subprocess.run(cmd, capture_output=True, timeout=30).returncode == 2
    print('PASS: exact admission, boundary contacts, 1e-30 violations, reference isolation, malformed inputs and CLI controls.')


if __name__ == '__main__':
    main()
