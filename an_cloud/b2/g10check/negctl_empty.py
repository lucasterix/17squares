"""negative controls for the EMPTY-leaf path of check_node.py (attempt 3 fix), run through check_chain.py.
usage: negctl_empty.py CHAINCERT (a chain certificate whose final node tree is an 'empty' leaf)"""
import sys, json, copy, subprocess
from fractions import Fraction as Q
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CHK = BASE + '/check2/check_chain.py'


def run(cert, name):
    fn = BASE + '/certs/negctl/empty_%s.json' % name
    json.dump(cert, open(fn, 'w'))
    p = subprocess.run([PY, CHK, fn], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()[-160:]


c0 = json.load(open(sys.argv[1]))
assert c0['final']['tree'].get('leaf') == 'empty'
i, j = c0['final']['tree']['pair']
res = []
rc, out = run(c0, 'genuine')
res.append(('genuine', rc, 0))
# N1: claim a far-apart pair (largest centre distance) as empty
X = [Q(v) for v in c0['final']['X']]; Y = [Q(v) for v in c0['final']['Y']]
n = len(X)
far = max(((a, b) for a in range(n) for b in range(a + 1, n)), key=lambda p: (X[p[0]] - X[p[1]]) ** 2 + (Y[p[0]] - Y[p[1]]) ** 2)
c = copy.deepcopy(c0); c['final']['tree']['pair'] = list(far); c['final']['empty'] = [list(far)]
rc, out = run(c, 'farpair'); res.append(('far pair %s claimed empty' % (far,), rc, 1))
# N2: enlarge the final box of square i (positions +1/2): some option becomes possible
c = copy.deepcopy(c0)
c['final']['rx'][i] = str(Q(c['final']['rx'][i]) + Q(1, 2)); c['final']['ry'][i] = str(Q(c['final']['ry'][i]) + Q(1, 2))
rc, out = run(c, 'bigbox'); res.append(('final box of square %d enlarged by 1/2' % i, rc, 1))
# N3: pair index out of range
c = copy.deepcopy(c0); c['final']['tree']['pair'] = [i, n + 3]
rc, out = run(c, 'badindex'); res.append(('pair index out of range', rc, 1))
# N4: separate the two squares by moving j's centre by 3 in x in the final box
c = copy.deepcopy(c0); c['final']['X'][j] = str(Q(c['final']['X'][j]) + 3)
rc, out = run(c, 'moved'); res.append(('square %d moved by 3' % j, rc, 1))
ok = 0
for name, rc, want in res:
    good = (rc == 0) if want == 0 else (rc != 0)
    ok += good
    print('%-45s exit %d expected %s -> %s' % (name, rc, 'accept' if want == 0 else 'reject', 'OK' if good else 'WRONG'))
print(json.dumps({'cert': sys.argv[1], 'controls_ok': ok, 'controls': len(res)}))
sys.exit(0 if ok == len(res) else 1)
