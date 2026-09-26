"""Deliverable (2), relaxation part (FLOAT): drop one hypothesis at a time from the Burns word LP and minimise
over the block angle b (and over the freed angle).
 - link hypotheses L1..L11 (separation + its cell) dropped one at a time;
 - angle hypotheses: one square's angle free in [-45, 45] deg (grid 1 deg, refined), others common / axis;
 - cells: all cell conditions dropped (common angles: no change by construction).
Writes runs/relax_tests.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '.')
import word
from word import *

t0 = time.process_time()
out = dict(links={}, angles={})


def G_drop(ang, drop):
    saved = word.LINKS
    word.LINKS = [l for l in saved if l[0] != drop]
    try:
        v = G(ang)
    finally:
        word.LINKS = saved
    return v


def min_b(fun, lo=25.0, hi=75.0, n=101):
    bs = np.linspace(lo, hi, n)*D2R
    vals = [fun(b) for b in bs]
    k = int(np.argmin(vals))
    a, c = bs[max(k-1, 0)], bs[min(k+1, n-1)]
    r = minimize_scalar(fun, bounds=(a, c), method='bounded', options=dict(xatol=1e-9))
    return (r.fun, r.x) if r.fun < vals[k] else (vals[k], bs[k])


for (name, *_rest) in LINKS:
    v, b = min_b(lambda b: G_drop(burns_angles(b), name))
    out['links'][name] = dict(min_L=v, at_b_deg=b/D2R, below_U=bool(v < U))
    print("drop %-4s: min_b LP = %.9f at b = %.4f deg  (%s U)" % (name, v, b/D2R, '<' if v < U else '>='), flush=True)

for q in BLOCK + FRAME:
    grid = np.arange(-45.0, 45.01, 2.5)
    best = (math.inf, None, None)
    for dd in grid:
        v, b = min_b(lambda b: G(burns_angles(b, {q: dd*D2R})), lo=40.0, hi=62.0, n=45)
        if v < best[0]:
            best = (v, dd, b)
    # refine around best dd
    r = minimize_scalar(lambda dd: min_b(lambda b: G(burns_angles(b, {q: dd*D2R})), lo=40.0, hi=62.0, n=45)[0],
                        bounds=(best[1] - 1, best[1] + 1), method='bounded', options=dict(xatol=1e-4))
    if r.fun < best[0]:
        best = (r.fun, r.x, None)
    out['angles'][str(q)] = dict(min_L=best[0], at_delta_deg=float(best[1]), below_U=bool(best[0] < U))
    print("free angle of sq %2d in [-45,45] deg: min = %.9f at delta = %.3f deg (%s U)" %
          (q, best[0], best[1], '<' if best[0] < U else '>='), flush=True)
out['cpu_s'] = time.process_time() - t0
json.dump(out, open('../runs/relax_tests.json', 'w'), indent=1)
print("cpu %.1f" % out['cpu_s'])
