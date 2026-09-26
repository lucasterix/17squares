"""burns_margins.py -- FLOAT: forcing margins of Burns's chain pairs (F2 rational data, vertex projections)
and the admissible (rho, a) radius of Lemma 6.2 for Burns -> results/burns_margins.json"""
import json, math, numpy as np
from fractions import Fraction as F
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
SQ = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in d['squares']]
def V(q):
    x, y, a = q; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return np.array([x, y]) + (R @ (0.5*np.array([[1, -1, -1, 1], [1, 1, -1, -1]]))).T
out = {}; pr = []
for A, B in [(3, 14), (14, 1), (1, 4), (4, 6), (6, 8)]:
    gs = []
    for X in (A, B):
        for k in range(4):
            ang = SQ[X][2] + k*np.pi/2; n = np.array([np.cos(ang), np.sin(ang)])
            gs.append((round(float(np.degrees(ang)) % 360, 5), X, k, float((V(SQ[B]) @ n).min() - (V(SQ[A]) @ n).max())))
    best = max(gs, key=lambda t: t[3])
    rest = sorted([t for t in gs if abs(t[0] - best[0]) > 1e-3], key=lambda t: -t[3])
    m = -rest[0][3]; dist = math.dist(SQ[A][:2], SQ[B][:2])
    out[f'{A}-{B}'] = dict(chain_normal_deg=best[0], chain_gap=best[3], margin=m, runner_up=rest[0][:3], centre_distance=dist)
    pr.append((m, dist)); print(A, B, out[f'{A}-{B}'])
a0 = min(m/(dd + 1) for m, dd in pr); out['a_max_deg_at_rho0'] = math.degrees(a0); out['rho_max_at_a0'] = min(m/2 for m, dd in pr)
print('Burns: a_max(rho=0) =', math.degrees(a0), 'deg; rho_max(a=0) =', out['rho_max_at_a0'])
json.dump(out, open('results/burns_margins.json', 'w'), indent=1)
