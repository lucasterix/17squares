"""xcheck_scan.py -- sanity cross-check (not a proof): float scan loss (tls_scan.js --evalfile) versus the
EXACT minimum (tls_exact.py) on random admissible rational 4-square configurations at L = V.
Float loss uses a sampled offset grid (non-decreasing indices), so float max-loss <= exact max-loss
is expected up to sliver misses; equality is typical.  Replay: python xcheck_scan.py"""
import json, math, os, random, subprocess, sys
from fractions import Fraction as Fr
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tls_exact as X
rng = random.Random(12345)
L = X.V
cfgs, exact = [], []
while len(cfgs) < 60:
    ob = []
    for i in range(4):
        t = Fr(rng.randint(20, 414), 1000) * (1 if rng.random() < .5 else -1)
        ob.append({'cx': Fr(rng.randint(750, 3925), 1000), 'cy': Fr(rng.randint(750, 3925), 1000), 't': t})
    P = X.polys_from_config(ob)
    try:
        X.check_admissible(P, L)
    except AssertionError:
        continue
    h, v = X.min_capacity_both(P, L, X.W0_TEST, want_witness=False)
    exact.append((16 - h['min'], 16 - v['min']))
    cfgs.append([{'x': float(o['cx']), 'y': float(o['cy']), 'ph': 2 * math.atan(float(o['t']))} for o in ob])
fn = os.path.join(HERE, 'controls', 'xcheck_cfgs.json')
json.dump(cfgs, open(fn, 'w', encoding='utf-8', newline='\n'))
res = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'tls_scan.js'), '--Lname', 'V', '--evalfile', fn]).decode())
agree = sum(1 for a, b in zip(exact, res) if a[0] == b[0] and a[1] == b[1])
over = sum(1 for a, b in zip(exact, res) if b[0] > a[0] or b[1] > a[1])
print('configs %d  exact==float %d  float>exact %d  (float>exact would be a float/geometry bug)' % (len(cfgs), agree, over))
for a, b in zip(exact, res):
    if a[0] != b[0] or a[1] != b[1]:
        print('  exact loss', a, 'float', b[:2])
assert over == 0
print('XCHECK DONE')
