"""Common uniform box of the M2 h-word bound (FLOAT; worst-vertex heuristic = UPPER estimate of the true box):
all 8 squares of the h-word deviate independently by +-w (block squares around the common b, frame squares around 0);
V(w, b) = min over the 2^8 sign vertices (and over the 4 parallel-link branches) of G_h (cells on).
Reports V(w, b) - U on a w-grid for b = b_M2 and b = b* (weakest angle), and the largest w with V >= U (bisection on
the vertex minimum), plus the same with cells off.  Also the pocket-assisted value at b_M2 (full word, disjunctive
pocket links, vertices over the 8 h-word squares only, a4/a7 at M2).
Writes runs/m2_box.json."""
import sys, json, math, time, itertools
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *

t0 = time.process_time()
BSTAR = 36.5746307964 * D2R


def vmin(w, b, cells=True, links=None, sq=None):
    links = LINKS_H if links is None else links
    sq = SQ_H if sq is None else sq
    best = (math.inf, None)
    for signs in itertools.product((-1, 1), repeat=len(SQ_H)):
        dev = {q: s * w for q, s in zip(SQ_H, signs)}
        v = G(m2_angles(b, dev=dev), links, sq, cells=cells)
        if v < best[0]:
            best = (v, signs)
    return best


def window(b, cells=True, hi=2.0, links=None, sq=None):
    lo = 0.0
    if vmin(hi * D2R, b, cells, links, sq)[0] >= U:
        return hi
    for _ in range(12):
        mid = 0.5 * (lo + hi)
        if vmin(mid * D2R, b, cells, links, sq)[0] >= U: lo = mid
        else: hi = mid
    return lo


out = dict()
for name, b in (('bM2', BM2), ('bstar', BSTAR), ('b38', 38.0 * D2R)):
    rows = []
    for wd in (0.01, 0.03, 0.1, 0.2, 0.3):
        v, sg = vmin(wd * D2R, b)
        rows.append(dict(w_deg=wd, V=v, V_minus_U=v - U, signs=sg))
    Wc = window(b, True)
    Wn = window(b, False)
    out[name] = dict(b_deg=b / D2R, F=F_chain(b), grid=rows, window_cells_deg=Wc, window_nocells_deg=Wn)
    print('%s b=%.4f F-U=%.3e : ' % (name, b / D2R, F_chain(b) - U) + ', '.join('w=%.2f:%+.2e' % (r['w_deg'], r['V_minus_U']) for r in rows) +
          '  window(cells)=%.4f deg window(nocells)=%.4f deg' % (Wc, Wn), flush=True)
# pocket-assisted value at the worst h-word vertex (estimate only): full word with disjunctive pocket links
FULLD = LINKS_H + LINKS_P_DISJ
for name, b in (('bM2', BM2), ('bstar', BSTAR)):
    for r in out[name]['grid']:
        dev = {q: s * r['w_deg'] * D2R for q, s in zip(SQ_H, r['signs'])}
        r['V_full_at_worst_h_vertex'] = G(m2_angles(b, dev=dev), FULLD, SQ_F, cells=True)
    print(name, 'full word at worst h-vertex:', ', '.join('w=%.2f:%+.2e' % (r['w_deg'], r['V_full_at_worst_h_vertex'] - U) for r in out[name]['grid']), flush=True)
out['cpu_s'] = time.process_time() - t0
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_box.json', 'w'), indent=1, default=str)
print('cpu %.1f s' % out['cpu_s'])
