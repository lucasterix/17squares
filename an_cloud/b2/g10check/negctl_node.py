"""negative controls for check_node.py: every tampered certificate must be REJECTED (exit 1);
the untampered one must be accepted (exit 0)."""
import sys
import json
import copy
import subprocess
from fractions import Fraction as Q

PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CHK = BASE + '/check2/check_node.py'


def run(cert, name, target=None):
    fn = BASE + '/certs/negctl/%s.json' % name
    json.dump(cert, open(fn, 'w'))
    args = [PY, CHK, fn] + ([target] if target else [])
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout.strip()[-250:]


def first_leaf(nd):
    """first leaf with status 'opt' in DFS order (Farkas leaves are scale invariant, so they are not
    suitable for the multiplier-scaling control)"""
    if 'leaf' in nd:
        return nd if nd['leaf'] == 'opt' else None
    for kid in nd['kids']:
        r = first_leaf(kid['sub'])
        if r is not None:
            return r
    return None


def main():
    src = sys.argv[1]
    base = json.load(open(src))
    res = []
    ex, out = run(base, 'pos_control')
    res.append(('positive (untampered)', ex, 0, out))
    # 1 wall line raised
    c = copy.deepcopy(base); a, b = c['wall_lines']['0'][0]; c['wall_lines']['0'][0] = [str(Q(a) + Q(1, 10000)), b]
    ex, out = run(c, 'n1'); res.append(('wall line a+1e-4', ex, 1, out))
    # 2 H line raised (first stored pair)
    c = copy.deepcopy(base); k = sorted(c['H_lines'])[0]; a, b = c['H_lines'][k][0]
    c['H_lines'][k][0] = [str(Q(a) + Q(1, 1000)), b]
    ex, out = run(c, 'n2'); res.append(('H line a+1e-3', ex, 1, out))
    # 3 box enlarged
    c = copy.deepcopy(base); c['r'] = ['1/5'] * c['n']
    ex, out = run(c, 'n3'); res.append(('r -> 0.2', ex, 1, out))
    # 4 target above claimed bound
    tb = str(Q(base['claimed_bound']) + Q(1, 1000))
    ex, out = run(base, 'n4', tb); res.append(('target = bound + 1e-3', ex, 1, out))
    # 5 reference angle of an active square perturbed
    c = copy.deepcopy(base)
    lf = first_leaf(c['tree'])
    tags = sorted(lf['mult'].items(), key=lambda kv: -kv[1])
    sq = json.loads(tags[0][0])[1]
    c['t'][sq] = str(Q(c['t'][sq]) + Q(1, 500))
    ex, out = run(c, 'n5'); res.append(('t[%d] + 2e-3' % sq, ex, 1, out))
    # 6 forced group replaced by a wrong option
    c = copy.deepcopy(base)
    i, j, g = c['forced'][0]
    p, k = g[0]
    c['forced'][0][2] = [[p, (k + 2) % 4]]
    ex, out = run(c, 'n6'); res.append(('forced (%d,%d) wrong option' % (i, j), ex, 1, out))
    # 7 multipliers doubled on first leaf
    c = copy.deepcopy(base)
    lf = first_leaf(c['tree'])
    lf['mult'] = {t: 2 * v for t, v in lf['mult'].items()}
    ex, out = run(c, 'n7'); res.append(('leaf multipliers x2', ex, 1, out))
    # 8 drop a branch kid (if any branch)
    c = copy.deepcopy(base)
    if 'branch' in c['tree']:
        c['tree']['kids'] = c['tree']['kids'][1:]
        ex, out = run(c, 'n8'); res.append(('drop branch kid', ex, 1, out))
    # 9 wall multiplier moved to a non-existent line
    c = copy.deepcopy(base)
    lf = first_leaf(c['tree'])
    t0, v0 = next(iter(lf['mult'].items()))
    lf['mult'].pop(t0); lf['mult'][json.dumps(['WL', 0, 7])] = v0
    ex, out = run(c, 'n9'); res.append(('multiplier on unknown row', ex, 1, out))
    ok = all(r[1] == r[2] for r in res)
    for r in res:
        print('%-32s exit=%d expected=%d %s' % (r[0], r[1], r[2], 'OK' if r[1] == r[2] else 'MISMATCH'))
    print(json.dumps({'cert': src, 'all_as_expected': ok, 'n': len(res)}))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
