"""Focused re-check of the uniform common box (FLOAT): for each half-width w on a grid, start coordinate descent
(alternatives -1,0,+1 per coordinate, sweeps until no improvement, greedy branches) from every sign pattern found
by common_box.py plus 8 random vertices; the final worst point is re-evaluated with full branch enumeration.
Writes runs/common_box_check.json."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
from word import *
from common_box import min_b, DIRS

t0 = time.process_time()
rng = np.random.default_rng(99)
prev = json.load(open('../runs/common_box_uniform.json'))
pats = []
for st in prev['steps']:
    s = tuple(st['signs'])
    if s not in pats: pats.append(s)
grid = [float(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [0.20, 0.215, 0.23]
res = []
for wdeg in grid:
    w = wdeg*D2R
    starts = [np.array(p) for p in pats] + [rng.choice([-1.0, 1.0], size=len(DIRS)) for _ in range(8)]
    scored = sorted([(min_b({q: s[i]*w for i, q in enumerate(DIRS)})[0], s) for s in starts], key=lambda t: t[0])
    best_v, best_s = scored[0]
    for (v, s) in scored[:3]:
        s = s.copy()
        while True:
            ch = False
            for i in range(len(DIRS)):
                for alt in (-1.0, 0.0, 1.0):
                    if alt == s[i]: continue
                    s2 = s.copy(); s2[i] = alt
                    v2 = min_b({q: s2[j]*w for j, q in enumerate(DIRS)})[0]
                    if v2 < v - 1e-12: v, s, ch = v2, s2, True
            if not ch: break
        if v < best_v: best_v, best_s = v, s
    vfull, bfull = min_b({q: best_s[i]*w for i, q in enumerate(DIRS)}, full=True)
    res.append(dict(w_deg=wdeg, worst_greedy=best_v, worst_full=vfull, b_deg=bfull/D2R, signs=best_s.tolist(),
                    ok=bool(min(best_v, vfull) >= U)))
    print("w=%.4f deg: worst (greedy) %.10f, full-enum %.10f at b=%.5f deg -> %s U ; signs %s" %
          (wdeg, best_v, vfull, bfull/D2R, '>=' if min(best_v, vfull) >= U else '<', best_s.tolist()), flush=True)
json.dump(dict(results=res, cpu_s=time.process_time() - t0), open('../runs/common_box_check.json', 'w'), indent=1)
print("cpu %.1f" % (time.process_time() - t0))
