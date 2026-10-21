"""Before/after demonstration for check item 6 (run 20260924-04, admission-release-v11). Standard library; no assert.

Builds the non-author check's mutant X-num-len-off-by-one (= mutants_v1.py 'A7c-num-len-off-by-one'):
verify_rational_packing_v1.py with 'if len(num) > MAX_DIGITS or' -> 'if len(num) > MAX_DIGITS + 1 or'.
(a) direct: on the grid with L = 10^4000/2 ("1"+"0"*4000+"/2") and L = 10^4000, v1 exits 2, the mutant exits 0;
(b) the v1 suite (release v1, unchanged) on the mutant exits 0: the survivor is reproduced;
(c) the v1.1 suite on the mutant exits 1 and fails exactly the two new S1 checks.
Usage: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/mutant_demo.py
Expected last line: MUTANT DEMO OK
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
V1DIR = HERE.parents[1]/'20260923-04'/'admission-release'/'v1'
V11DIR = HERE/'v11'
OLD, NEW = 'if len(num) > MAX_DIGITS or', 'if len(num) > MAX_DIGITS + 1 or'


def grid(L):
    return {'L': L, 'squares': [{'x': '%d/2' % (2*(i % 5)+1), 'y': '%d/2' % (2*(i//5)+1), 'cos': '1', 'sin': '0'}
                                for i in range(17)]}


def main():
    src = (V11DIR/'verify_rational_packing_v1.py').read_text()
    ok = src.count(OLD) == 1 and src == (V1DIR/'verify_rational_packing_v1.py').read_text()
    with tempfile.TemporaryDirectory(prefix='mutdemo-', dir=str(HERE/'work')) as t:
        tmp = Path(t)
        mdir = tmp/'mutant'; mdir.mkdir()
        mut = mdir/'verify_rational_packing_v1.py'
        mut.write_text(src.replace(OLD, NEW, 1))
        for label, L in (('4001-digit numerator / 1-digit denominator', '1' + '0'*4000 + '/2'),
                         ('4001-digit string integer', '1' + '0'*4000)):
            p = tmp/'c.json'
            p.write_text(json.dumps(grid(L)))
            cv = subprocess.run([sys.executable, '-I', '-B', str(V11DIR/'verify_rational_packing_v1.py'), '--', str(p)],
                                capture_output=True).returncode
            cm = subprocess.run([sys.executable, '-I', '-B', str(mut), '--', str(p)], capture_output=True).returncode
            print('(a) %s: v1 verifier exit %d, mutant exit %d' % (label, cv, cm))
            ok = ok and cv == 2 and cm == 0
        res = {}
        for tag, suite in (('v1 suite', V1DIR/'test_verifier_v1.py'), ('v1.1 suite', V11DIR/'test_verifier_v1.py')):
            sj = tmp/('%s.json' % tag.replace(' ', '_'))
            r = subprocess.run([sys.executable, '-B', str(suite), '--target', str(mut), '--summary-json', str(sj),
                                '--tmpdir', str(tmp/('w_' + tag.replace(' ', '_')))], capture_output=True, timeout=3600)
            data = json.loads(sj.read_text())
            res[tag] = (r.returncode, data['failed'])
            print('(%s) %s on the mutant: exit %d, failed %s' % ('b' if tag == 'v1 suite' else 'c', tag, r.returncode,
                                                                  data['failed']))
        want = [['S1', 'numerator of 4001 digits over a 1-digit denominator: exit 2 INPUT_REJECTED'],
                ['S1', 'string integer of 4001 digits: exit 2 INPUT_REJECTED']]
        ok = ok and res['v1 suite'] == (0, []) and res['v1.1 suite'][0] == 1 and res['v1.1 suite'][1] == want
    print('MUTANT DEMO OK' if ok else 'MUTANT DEMO FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
