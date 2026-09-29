"""negative controls for localisation certificates (check_chain.py 'localised' finals)."""
import sys, json, copy, subprocess
from fractions import Fraction as Q
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CHK = BASE + '/check2/check_chain.py'
def run(c, nm):
    fn = BASE + '/certs/negctl/loc_%s.json' % nm
    json.dump(c, open(fn, 'w'))
    p = subprocess.run([PY, CHK, fn], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()[-160:]
c0 = json.load(open(sys.argv[1]))
def t1(c): c['final']['localised']['radius'] = '1/200'
def t2(c): c['steps'] = c['steps'][:-1]
def t3(c): c['final']['localised']['core'] = c['final']['localised']['core'][:-1]
def t4(c): c['final']['localised']['radius'] = '1/50'
def t5(c):  # enlarge the theorem box B0 for a core square
    c['B0']['rx'][7] = str(Q(c['B0']['rx'][7]) * 2)
tests = [('positive', lambda c: None, 0), ('radius 1/200 (< actual)', t1, 1), ('drop last step', t2, 1),
         ('core list shortened', t3, 1), ('radius 1/50 (> LOCAL-E1)', t4, 1), ('B0 enlarged', t5, 1)]
allok = True
for k, (nm, f, exp) in enumerate(tests):
    c = copy.deepcopy(c0); f(c); rc, out = run(c, 'n%d' % k); ok = rc == exp; allok &= ok
    print('%-26s exit=%d expected=%d %s' % (nm, rc, exp, 'OK' if ok else 'FAIL ' + out))
print(json.dumps({'cert': sys.argv[1], 'all_as_expected': allok, 'n': len(tests)}))
sys.exit(0 if allok else 1)
