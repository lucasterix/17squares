"""Exact-pattern profiles of the M2 word (FLOAT):
  F(b)                     = h-word (forked chain) bound, closed form;
  Hfull(b) = min_{a4,a7} G_full(b, a4, a7)   (full stressed word, block angle b, frame exactly axis-parallel)
  Hsub(b)  for the pocket sub-words: chain + 4-branch (P1-P5), chain + 7/bottom branch (P6-P9)
The minimisation over (a4, a7) uses a coarse grid (+-12 deg) plus Nelder-Mead; values are UPPER estimates of the minima.
Writes runs/m2_profile.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *

t0 = time.process_time()
FULL = LINKS_H + LINKS_P
SUB4 = LINKS_H + [l for l in LINKS_P if l[0] in ('P1', 'P2', 'P3', 'P4', 'P5')]
SQ4 = SQ_H + [4, 16]
SUB7 = LINKS_H + [l for l in LINKS_P if l[0] in ('P6', 'P7', 'P8', 'P9')]
SQ7 = SQ_H + [9, 2, 7, 1]


def min_pocket(b, links, sq, cells=False, grid=13, span=12.0):
    best = (math.inf, None)
    use4 = 4 in sq; use7 = 7 in sq
    g4 = np.linspace(A4M2 / D2R - span, A4M2 / D2R + span, grid) if use4 else [A4M2 / D2R]
    g7 = np.linspace(A7M2 / D2R - span, A7M2 / D2R + span, grid) if use7 else [A7M2 / D2R]
    for x in g4:
        for y in g7:
            v = G(m2_angles(b, x * D2R, y * D2R), links, sq, cells=cells)
            if v < best[0]:
                best = (v, (x, y))
    fun = lambda p: G(m2_angles(b, p[0] * D2R, p[1] * D2R), links, sq, cells=cells)
    for s in (best[1], (A4M2 / D2R, A7M2 / D2R)):
        r = minimize(fun, np.array(s), method='Nelder-Mead', options=dict(maxfev=300, xatol=1e-6, fatol=1e-11))
        if r.fun < best[0]:
            best = (r.fun, tuple(r.x))
    return best


out = dict(rows=[])
for bd in [30, 32, 34, 35, 36, 36.5746, 37, 38, 39, 39.5, 40, 40.25, 40.5007603, 40.75, 41, 42, 44]:
    b = bd * D2R
    Fv = F_chain(b)
    hf, af = min_pocket(b, FULL, SQ_F)
    h4, a4 = min_pocket(b, SUB4, SQ4)
    h7, a7 = min_pocket(b, SUB7, SQ7)
    row = dict(b_deg=bd, F=Fv, Hfull=hf, arg_full=af, H4=h4, arg4=a4, H7=h7, arg7=a7)
    out['rows'].append(row)
    print('b=%8.4f  F=%.7f  Hfull=%.7f (a4,a7)=(%.3f,%.3f)  H4=%.7f  H7=%.7f' % (bd, Fv, hf, af[0], af[1], h4, h7), flush=True)
out['cpu_s'] = time.process_time() - t0
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_profile.json', 'w'), indent=1)
print('cpu %.1fs' % out['cpu_s'])
