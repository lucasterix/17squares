"""Common uniform box for the explicit (human) bounds of Proposition dev (FLOAT).  Same search as common_box.py
(worst-sign vertex + random vertices + coordinate descent, bisection on the half-width) with G replaced by
max(chain_dev, pocket_dev) (psi maximised).  Writes runs/common_box_dev.json."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
from word import BLOCK, FRAME, D2R, U, LB, BB, burns_angles
import devbound as DB

rng = np.random.default_rng(5)
DIRS = BLOCK + FRAME
t0 = time.process_time()
scan = json.load(open('../runs/devbound_dirs.json'))['dirs']
signs0 = [1.0 if scan['%d+' % q]['rate_0.0001'] >= scan['%d-' % q]['rate_0.0001'] else -1.0 for q in DIRS]
rates = {q: max(scan['%d+' % q]['rate_0.0001'], scan['%d-' % q]['rate_0.0001'], 0) for q in DIRS}
fo = sum(rates.values())
print("first-order additive estimate: w = %.5f deg (sum %.4f /rad)" % ((LB - U)/fo/D2R, fo), flush=True)


def mb(dev):
    return DB.min_over_b(dev, lo=-2.0, hi=2.0, n=17)[0]


def worst(w):
    cands = [np.array(signs0)] + [rng.choice([-1.0, 1.0], size=len(DIRS)) for _ in range(20)]
    vals = sorted([(mb({q: s[i]*w for i, q in enumerate(DIRS)}), s) for s in cands], key=lambda t: t[0])
    v, s = vals[0]
    for sweep in range(2):
        ch = False
        for i in range(len(DIRS)):
            for alt in (-1.0, 0.0, 1.0):
                if alt == s[i]: continue
                s2 = s.copy(); s2[i] = alt
                v2 = mb({q: s2[j]*w for j, q in enumerate(DIRS)})
                if v2 < v - 1e-12: v, s, ch = v2, s2, True
        if not ch: break
    return v, s


lo, hi = 0.0, 0.2
steps = []
for it in range(10):
    mid = 0.5*(lo + hi)
    v, s = worst(mid*D2R)
    steps.append(dict(w_deg=mid, worst=v, ok=bool(v >= U), signs=s.tolist()))
    print("w=%.5f deg worst=%.10f %s" % (mid, v, '>=U' if v >= U else '<U'), flush=True)
    if v >= U: lo = mid
    else: hi = mid
json.dump(dict(first_order_estimate_deg=(LB - U)/fo/D2R, steps=steps, result_deg=lo, cpu_s=time.process_time() - t0),
          open('../runs/common_box_dev.json', 'w'), indent=1)
print("common box (explicit bounds): %.5f deg; cpu %.1f" % (lo, time.process_time() - t0))
