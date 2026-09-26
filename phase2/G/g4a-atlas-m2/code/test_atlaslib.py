import sys, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
import numpy as np
from atlaslib import *
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/data/basins_all.json'))
B = sorted(B, key=lambda b: b['L'])
for b in B[:8]:
    P = np.array(b['sq'], float); P, L, w, h = normalize(P)
    t0 = time.time()
    rows, lam, pos, tol, vv = analyse_stress(P, L)
    tk = type_key(P, rows, pos); fp = frame_pattern(P, rows, pos, L)
    W = WordLP(P, L, rows, pos)
    g0 = W.G()
    print('%.9f key=%s frame=%s ngroups=%d groups=%s links=%d G0-L=%.2e tol=%g vv=%s %.2fs' % (L, tk, fp, len(W.groups), [(round(g['t'],3), g['sq']) for g in W.groups], len(W.links), g0 - L, tol, vv, time.time()-t0))
