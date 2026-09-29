"""negative controls for window-tree certificates (pair splits / angle splits) checked by check_chain.py."""
import sys, json, copy, subprocess
from fractions import Fraction as Q
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CHK = BASE + '/check2/check_chain.py'

def run(cert, name):
    fn = BASE + '/certs/negctl/tree_%s.json' % name
    json.dump(cert, open(fn, 'w'))
    p = subprocess.run([PY, CHK, fn], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()[-200:]

def find(c, key):
    """first chain node whose final contains key (DFS)"""
    f = c.get('final', {})
    if key in f:
        return c
    for kid in f.get('kids', []):
        r = find(kid, key)
        if r is not None:
            return r
    return None

src = sys.argv[1]
c0 = json.load(open(src))
tests = [('positive (untampered)', lambda c: True, 0)]
def p1(c):
    nd = find(c, 'split_pair')
    if nd is None: return False
    nd['final']['kids'] = nd['final']['kids'][:-1]; return True
def p2(c):
    nd = find(c, 'split_pair')
    if nd is None: return False
    kid = nd['final']['kids'][0]; i, j = nd['final']['split_pair']
    for ch in kid['choices']:
        if ch[0] == i and ch[1] == j:
            p, k = ch[2][0]; ch[2] = [[p, (k + 1) % 4]]
    return True
def p3(c):
    nd = find(c, 'split_pair')
    if nd is None: return False
    nd['final']['kids'][1]['B0']['rx'][0] = str(Q(nd['final']['kids'][1]['B0']['rx'][0]) / 2); return True
def a1(c):
    nd = find(c, 'split')
    if nd is None: return False
    nd['final']['at'] = str(Q(nd['final']['at']) + Q(1, 10 ** 6)); return True
def a2(c):
    nd = find(c, 'split')
    if nd is None: return False
    k = nd['final']['kids'][1]; i = int(nd['final']['split'])
    k['B0']['elo'][i] = str(Q(k['B0']['elo'][i]) + Q(1, 10 ** 5)); return True
tests += [('pair split: drop a kid', p1, 1), ('pair split: kid group changed', p2, 1),
          ('pair split: kid box shrunk', p3, 1), ('angle split: at moved', a1, 1), ('angle split: gap', a2, 1)]
allok = True; ran = 0
for k, (nm, f, exp) in enumerate(tests):
    c = copy.deepcopy(c0)
    if not f(c):
        print('%-30s n/a (no such split in this tree)' % nm); continue
    rc, out = run(c, 'n%d' % k); ran += 1
    ok = (rc == exp); allok &= ok
    print('%-30s exit=%d expected=%d %s' % (nm, rc, exp, 'OK' if ok else 'FAIL  ' + out))
print(json.dumps({'cert': src, 'all_as_expected': allok, 'n': ran}))
sys.exit(0 if allok else 1)
