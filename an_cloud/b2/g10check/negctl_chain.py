"""negative controls for check_chain.py: tampered chain certificates must be REJECTED (exit 1); the untampered one accepted."""
import sys, json, copy, subprocess
from fractions import Fraction as Q
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CHK = BASE + '/check2/check_chain.py'

def run(cert, name, target=None):
    fn = BASE + '/certs/negctl/chain_%s.json' % name
    json.dump(cert, open(fn, 'w'))
    p = subprocess.run([PY, CHK, fn] + ([target] if target else []), capture_output=True, text=True)
    return p.returncode, p.stdout.strip()[-200:]

src = sys.argv[1]
c0 = json.load(open(src))
tests = [('positive (untampered)', lambda c: None, 0)]
def t1(c):  # claim a tighter bound than the multipliers give
    tr = c['steps'][0]['tight'][0]; tr['bound'] = str(Q(tr['bound']) + Q(1, 1000))
def t2(c):  # shrink next x-range of square 0 beyond the proven range
    nx = c['steps'][0]['next']; nx['rx'][0] = str(Q(nx['rx'][0]) / 2)
    if len(c['steps']) > 1: c['steps'][1]['rx'][0] = nx['rx'][0]
def t3(c):  # shrink the next angle range below the proven range (upper end /3), keep records consistent
    nx = c['steps'][0]['next']; k = max(range(len(nx['ehi'])), key=lambda i: Q(nx['ehi'][i]))
    nx['ehi'][k] = str(Q(nx['ehi'][k]) / 3); nx['w'][k] = str(max(abs(Q(nx['elo'][k])), abs(Q(nx['ehi'][k]))))
    if len(c['steps']) > 1:
        c['steps'][1]['ehi'][k] = nx['ehi'][k]; c['steps'][1]['w'][k] = nx['w'][k]
def t4(c):  # enlarge B0 (theorem box) without redoing the proof
    c['B0']['rx'][3] = str(Q(c['B0']['rx'][3]) * 2)
def t5(c):  # check against a higher target T = cert target + 1/100 (false claim: the reference basin lies in B0)
    c['target'] = str(Q(c['target']) + Q(1, 100))
    return str(Q(c['target']))
def t6(c):  # final certificate on a different (bigger) box
    c['final']['rx'][5] = str(Q(c['final']['rx'][5]) + Q(1, 100))
def t7(c):  # drop the second option of a forced pair claim in step 0 (claim a wrong option)
    f = c['steps'][0]['forced'][0]; i, j, grp = f; p, k = grp[0]; grp[0] = [p, (k + 2) % 4]
def t8(c):  # scale the multipliers of a tightening record (safe bound changes)
    tr = c['steps'][0]['tight'][1]; tr['mult'] = {k: 3 * v for k, v in tr['mult'].items()}
def t9(c):  # change a reference angle in the next box
    nx = c['steps'][0]['next']; nx['t'][2] = str(Q(nx['t'][2]) + Q(1, 1000))
tests += [('tight bound +1e-3', t1, 1), ('next rx[0] halved', t2, 1), ('next ehi[max] /3', t3, 1),
          ('B0 rx[3] doubled', t4, 1), ('checked at T+0.01', t5, 1), ('final box rx[5]+0.01', t6, 1),
          ('forced pair wrong option', t7, 1), ('tight multipliers x3', t8, 1), ('next t[2] changed', t9, 1)]
allok = True
for k, (nm, f, exp) in enumerate(tests):
    c = copy.deepcopy(c0); tg = f(c)
    rc, out = run(c, 'n%d' % k, tg)
    ok = (rc == exp); allok &= ok
    print('%-28s exit=%d expected=%d %s' % (nm, rc, exp, 'OK' if ok else 'FAIL  ' + out))
print(json.dumps({'cert': src, 'all_as_expected': allok, 'n': len(tests)}))
sys.exit(0 if allok else 1)
