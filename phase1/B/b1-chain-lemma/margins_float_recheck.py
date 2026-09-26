"""margins_float_recheck.py -- independent float re-check of the E1 forcing margins (vertex projections,
no omega formula, numpy) -> results/margins_float_recheck.json"""
import sys, json, numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E
SQ = [(float(x), float(y), float(a)) for (x, y, a) in E.SQ]
def V(q):
    x, y, a = q; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return np.array([x, y]) + (R @ (0.5*np.array([[1, -1, -1, 1], [1, 1, -1, -1]]))).T
out = {}
for A, B in [(2, 6), (6, 3), (3, 8), (8, 0), (0, 14)]:
    gs = []
    for X in (A, B):
        for k in range(4):
            ang = SQ[X][2] + k*np.pi/2; n = np.array([np.cos(ang), np.sin(ang)])
            gs.append((round(float(np.degrees(ang)) % 360, 6), float((V(SQ[B]) @ n).min() - (V(SQ[A]) @ n).max())))
    best = max(gs, key=lambda t: t[1])
    m = -max(g for ang, g in gs if abs(ang - best[0]) > 1e-6)
    out[f'{A}-{B}'] = dict(chain_normal_deg=best[0], chain_gap=best[1], margin=m)
    print(A, B, out[f'{A}-{B}'])
json.dump(out, open('results/margins_float_recheck.json', 'w'), indent=1)
