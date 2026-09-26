"""Relaxation tests of the M2 word (exact pattern, cells off, FLOAT):
 (a) h-word minus one link: min over b in [20, 60] deg of the LP  (load-bearing test for the forked chain)
 (b) full word minus one link: min over (b, a4, a7) in the +-6 deg box around M2 (Nelder-Mead from M2 + 1-D scans)
 (c) full word with one angle freed in [-45, 45] deg (others at M2): where does the bound drop below U?
Writes runs/m2_relax.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize, minimize_scalar
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *

t0 = time.process_time()
FULL = LINKS_H + LINKS_P
out = dict(h_drop={}, full_drop={}, free_angle={})


def min_b_h(links):
    f = lambda b: G(m2_angles(b), links, SQ_H, cells=False)
    bs = np.linspace(20, 60, 81) * D2R
    vals = [f(b) for b in bs]
    k = int(np.argmin(vals))
    r = minimize_scalar(f, bounds=(bs[max(k - 1, 0)], bs[min(k + 1, 80)]), method='bounded', options=dict(xatol=1e-9))
    return (r.fun, r.x / D2R) if r.fun < vals[k] else (vals[k], bs[k] / D2R)


v, bb = min_b_h(LINKS_H)
print('h-word complete: min_b = %.9f at %.4f deg' % (v, bb))
out['h_complete'] = [v, bb]
for l in LINKS_H:
    links = [x for x in LINKS_H if x[0] != l[0]]
    v, bb = min_b_h(links)
    out['h_drop'][l[0]] = [v, bb]
    print('h-word minus %s: min_b = %.6f at %.3f deg  (%s U)' % (l[0], v, bb, '>' if v > U else '<'), flush=True)


def min_box_full(links, box=6.0):
    p0 = np.array([BM2 / D2R, A4M2 / D2R, A7M2 / D2R])
    lo, hi = p0 - box, p0 + box
    fun = lambda p: G(m2_angles(*(np.clip(p, lo, hi) * D2R)), links, SQ_F, cells=False)
    best = (fun(p0), p0)
    for j in range(3):
        for x in np.linspace(lo[j], hi[j], 13):
            p = p0.copy(); p[j] = x
            vv = fun(p)
            if vv < best[0]:
                best = (vv, p)
    for s in (p0, best[1]):
        r = minimize(fun, s, method='Nelder-Mead', options=dict(maxfev=400, xatol=1e-7, fatol=1e-11))
        if r.fun < best[0]:
            best = (r.fun, np.clip(r.x, lo, hi))
    return best[0], [round(float(x), 4) for x in best[1]]


v, arg = min_box_full(FULL)
print('full word complete: min over +-6 deg box = %.9f at %s' % (v, arg))
out['full_complete'] = [v, arg]
for l in FULL:
    links = [x for x in FULL if x[0] != l[0]]
    v, arg = min_box_full(links)
    out['full_drop'][l[0]] = [v, arg]
    print('full minus %s: min = %.6f at %s  (%s L_M2, %s U)' % (l[0], v, arg, '>=' if v >= LM2 - 1e-9 else '<', '>' if v > U else '<'), flush=True)
# (c) one angle freed
for q in SQ_F:
    worst = (math.inf, None)
    for dd in np.linspace(-45, 45, 91):
        v = G(m2_angles(dev={q: dd * D2R}), FULL, SQ_F, cells=False)
        if v < worst[0]:
            worst = (v, dd)
    # first deviation (in |dd|) at which the bound drops below U
    first = None
    for dd in sorted(np.linspace(-45, 45, 181), key=abs):
        if G(m2_angles(dev={q: dd * D2R}), FULL, SQ_F, cells=False) < U:
            first = float(dd); break
    out['free_angle'][str(q)] = dict(min=worst[0], at=float(worst[1]), first_below_U=first)
    print('free angle sq %2d: min over [-45,45] = %.6f at %+.1f deg; first below U at %s' % (q, worst[0], worst[1], first), flush=True)
out['cpu_s'] = time.process_time() - t0
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_relax.json', 'w'), indent=1)
print('cpu %.1f s' % out['cpu_s'])
