"""Local refinement of the directions used by the best level-0 mechanism (vendored b4 DP + Dinkelbach), FLOAT.
Keeps the directions of the incumbent mechanism (so the bound is monotone), adds local fine grids around them.
Usage: grid_refine.py ID start_json rounds"""
import sys, os, json, time, math
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dinkelbach_level0 import load, exact_normals, dinkel, U, TB
from cclib import normalize
idq = sys.argv[1]; start = json.load(open(sys.argv[2])); rounds = int(sys.argv[3])
P, L, w, h = normalize(np.array(load(idq)['sq'], float))
EX = exact_normals(P)
def used_dirs(r):
    ds = {round(r['dir'] % 180.0, 9)}
    for t in r['turns']:
        for x in t[1:4]:
            ds.add(round(float(x) % 180.0, 9))
    return sorted(ds)
cur = dict(bound=start.get('bound', L - start.get('slack', 1)), turns=start['turns'], dir=start['dir'])
hist = [('start', L - cur['bound'])]
width, step = 2.5, 0.1
for rnd in range(rounds):
    ud = used_dirs(cur)
    base = [x % 180.0 for x in list(EX) + [0.0, 90.0]]
    nonnormal = [d for d in ud if min(min(abs(d - b), 180 - abs(d - b)) for b in base) > 1e-6]
    extra = list(EX) + [0.0, 90.0] + ud
    for d in nonnormal:
        extra += list(np.arange(d - width, d + width + 1e-9, step))
    t0 = time.time()
    best, _ = dinkel(P, L, 0, extra)
    if best['bound'] > cur['bound']:
        cur = best
    hist.append((rnd, width, step, len(extra), L - cur['bound'], time.time() - t0))
    print(idq, 'round', rnd, 'width', width, 'step', step, 'ndirs', len(extra), 'slack %.6f margin %.6f nsq %d %.0fs' % (L - cur['bound'], L - U, len(cur['squares']) if 'squares' in cur else -1, time.time() - t0), flush=True)
    width, step = width / 20, step / 20
json.dump(dict(id=idq, L=L, margin=L - U, slack=L - cur['bound'], bound=cur['bound'], dir=cur['dir'], turns=cur['turns'],
               squares=cur.get('squares'), hist=hist), open(os.path.join(HERE, '..', 'runs', 'refine_%s.json' % idq), 'w'), indent=1)
