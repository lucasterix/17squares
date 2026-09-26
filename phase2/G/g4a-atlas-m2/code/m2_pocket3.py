"""Second M2 pocket structure S3 = {2,9,13,4,11,16,8,7,1,0,14}: closed form F3(b, a, a7) (hand derivation) versus the word LP
(cells off, exact pattern), and the exact-pattern bound max(F, F2, F3) around M2 (FLOAT).
Angles: b block (13, 8, 0), a = angle of 4 in (0, pi/2) (47.99 deg; n4 = u_{a+pi/2}), a7 = angle of 7 (42.62 deg; n7 = u_{a7+pi/2}).
Hypotheses (links): 2 <_x 9, 9 <_u 13 (n13), 13 <_u 4 (n13), 11 <_y 16, 16 <_{n4} 4 (n4), 4 <_v 8 (n8), 8 <_u 0, 0 <_u 14 (n0),
8 <_{n7} 7 (n7), 7 <_{n7} 1 (n7); all squares contained; 2, 9, 11, 16, 1, 14 axis-parallel.
Derivation: lower bound on v.z8 from the u-feed (left wall, floor -> 9 -> 13 -> 4) and the n4-feed (floor -> 11 -> 16 -> 4)
mixed at 4 (v = tan(a-b) u + sec(a-b) n4), upper bound on v.z8 from the u-chain 8 -> 0 -> 14 (top-right corner) and the
n7-chain 8 -> 7 -> 1 (top-left corner) mixed at 8 (v = tan(a7-b) u + sec(a7-b) n7); valid for b < a7 and b < a < b + pi/2.
Writes runs/m2_pocket3.json."""
import sys, json, math
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *
from m2_pocket import F2, S2_LINKS, S2_SQ

A_M2 = A4M2 + math.pi / 2


def F3(b, a, a7):
    c, s = math.cos(b), math.sin(b)
    ta, sa = math.tan(a - b), 1 / math.cos(a - b)
    t7, s7 = math.tan(a7 - b), 1 / math.cos(a7 - b)
    oab, o7 = om(a - b), om(b - a7)
    rhs = (ta * (2 * c + s + 1 + oab / 2) + sa * (math.sin(a) / 2 + 1.5 * math.cos(a) + (math.sin(a) + math.cos(a)) / 2 + 0.5)
           + 0.5 + oab / 2 + t7 * ((c + s) + 1.5) + s7 * ((math.sin(a7) + math.cos(a7)) + 1 + o7 / 2))
    den = t7 * (c + s) + s7 * math.cos(a7) + sa * math.sin(a)
    return rhs / den


S3_LINKS = [l for l in LINKS_H + LINKS_P if l[0] in ('K3', 'K4', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9')]
S3_SQ = [2, 9, 13, 4, 11, 16, 8, 7, 1, 0, 14]

if __name__ == '__main__':
    out = dict(check=[])
    for (bd, ad, a7d) in ((BM2 / D2R, A_M2 / D2R, A7M2 / D2R), (39.0, 47.0, 42.0), (41.0, 49.0, 44.0), (37.0, 45.0, 40.0)):
        b, a, a7 = bd * D2R, ad * D2R, a7d * D2R
        lp = G(m2_angles(b, a - math.pi / 2, a7), S3_LINKS, S3_SQ, cells=False)
        out['check'].append(dict(b=bd, a=ad, a7=a7d, F3=F3(b, a, a7), LP=lp))
        print('b=%.4f a=%.4f a7=%.4f  F3=%.12f LP=%.12f diff=%.1e' % (bd, ad, a7d, F3(b, a, a7), lp, F3(b, a, a7) - lp))
    # exact-pattern max(F, F2, F3) near M2
    fun = lambda p: max(F_chain(p[0] * D2R), F2(p[0] * D2R, p[1] * D2R), F3(p[0] * D2R, p[1] * D2R, p[2] * D2R))
    p0 = np.array([BM2 / D2R, A_M2 / D2R, A7M2 / D2R])
    best = (fun(p0), p0)
    rng = np.random.default_rng(3)
    for k in range(40):
        s0 = p0 + rng.uniform(-6, 6, 3)
        r = minimize(fun, s0, method='Nelder-Mead', options=dict(maxfev=2000, xatol=1e-9, fatol=1e-13))
        if r.fun < best[0]:
            best = (r.fun, r.x)
    print('min over +-6 deg starts of max(F,F2,F3) = %.12f at %s ; L_M2 = %.12f ; diff %.1e' % (best[0], np.round(best[1], 5), LM2, best[0] - LM2))
    e = 1e-6
    grads = []
    for fn in (lambda p: F_chain(p[0] * D2R), lambda p: F2(p[0] * D2R, p[1] * D2R), lambda p: F3(p[0] * D2R, p[1] * D2R, p[2] * D2R)):
        g = [(fn(p0 + e * np.eye(3)[j]) - fn(p0 - e * np.eye(3)[j])) / (2 * e) for j in range(3)]
        grads.append(g)
    print('gradients per degree at M2 (F, F2, F3):', np.round(grads, 5).tolist())
    out.update(max_min=best[0], argmin=list(best[1]), grads_per_deg=grads)
    json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_pocket3.json', 'w'), indent=1)
