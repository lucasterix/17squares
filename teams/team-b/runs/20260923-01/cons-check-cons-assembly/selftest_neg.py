"""Mutation self-test of check_exact.py and the master verifier copy (discriminating power).

Builds, in out/neg/, mutated copies of the best export FP-CA-00 (read-only source):
  wall  : square 0 moved so one vertex leaves the container by 1e-9
  pair  : the minimal-gap pair of FP-CA-00 pulled together (centre difference scaled by 1-1e-9)
  shrink: L replaced by 4675530093/10^9 < U, squares unchanged (geometry must fail: walls)
and checks the comparator on L = 4675530093/10^9 (< U) and 4675530094/10^9 (> U).
Expected: both checkers reject wall/pair/shrink; comparator gives less/greater.
Usage: python selftest_neg.py
"""
import json
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_exact as ce  # own checker only

SRC = HERE.parent / 'cons-assembly' / 'exact' / 'final' / 'FP-CA-00.exact.json'
NEG = HERE / 'out' / 'neg'
NEG.mkdir(parents=True, exist_ok=True)


def dump(d, name):
    p = NEG / name
    with open(p, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(d, fh, indent=1)
    return p


def master(p):
    r = subprocess.run([sys.executable, str(HERE / 'inputs' / 'verify_rational_packing.py'), str(p)],
                       capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout).get('geometry')


base = json.loads(SRC.read_text())
base_res = ce.check(SRC)
out = {'base_min_pair': base_res['min_pair']}

# wall mutation: shift square 0 left so that its leftmost vertex is at -1e-9
d = json.loads(SRC.read_text())
S = [(ce.parse_rat(r['x']), ce.parse_rat(r['y']), ce.parse_rat(r['cos']), ce.parse_rat(r['sin'])) for r in d['squares']]
x, y, c, s = S[0]
minx = min(v[0] for v in ce.verts(S[0]))
d['squares'][0]['x'] = str(x - minx - Q(1, 10 ** 9))
p = dump(d, 'wall.json')
out['wall'] = {'own_feasible': ce.check(p)['feasible'], 'master': master(p)}

# pair mutation: pull the minimal-gap pair together
d = json.loads(SRC.read_text())
i, j = base_res['min_pair']
xi, yi, ci, si = S[i]
xj, yj, cj, sj = S[j]
dx, dy = xj - xi, yj - yi
# scale the centre difference of the minimal-gap pair by (1 - 1e-9): every axis gap drops by ~1e-9
lam = 1 - Q(1, 10 ** 9)
d['squares'][j]['x'] = str(xi + lam * dx)
d['squares'][j]['y'] = str(yi + lam * dy)
p = dump(d, 'pair.json')
r = ce.check(p)
out['pair'] = {'own_feasible': r['feasible'], 'own_min_pair_gap_float': r['min_pair_best_gap_float'],
               'master': master(p)}

# shrink mutation: L -> 4675530093/10^9 (below U), same squares
d = json.loads(SRC.read_text())
d['L'] = '4675530093/1000000000'
p = dump(d, 'shrink.json')
r = ce.check(p)
out['shrink'] = {'own_feasible': r['feasible'], 'own_cmpU': r['compare_U'], 'master': master(p)}

out['cmp_below'] = ce.compare_U(Q(4675530093, 10 ** 9))
out['cmp_above'] = ce.compare_U(Q(4675530094, 10 ** 9))
out['cmp_lo'] = ce.compare_U(ce.LO)
out['cmp_hi'] = ce.compare_U(ce.HI)
ok = (not out['wall']['own_feasible'] and out['wall']['master'] == (1, 'FAIL') and
      not out['pair']['own_feasible'] and out['pair']['master'] == (1, 'FAIL') and
      not out['shrink']['own_feasible'] and out['shrink']['master'] == (1, 'FAIL') and
      out['cmp_below'] == 'less' and out['cmp_above'] == 'greater')
out['all_expected'] = ok
with open(HERE / 'out' / 'selftest_neg.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh, indent=1, default=str)
    fh.write('\n')
print(json.dumps(out, default=str))
