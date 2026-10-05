"""Numerical untied-weight LP for an explicit frame pattern (grid angles, exploration).
Usage: python3 run_untied_pattern.py f 'corners' 'nB,nR,nT,nL' [step_deg] [D]"""
import sys, time, pickle, numpy as np
from untied_lp import untied_systems, UntiedClassLP
L = 4.675530093604551
f = int(sys.argv[1]); corners = [c for c in sys.argv[2].split(',') if c]
nB, nR, nT, nL = map(int, sys.argv[3].split(','))
step = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
D = float(sys.argv[5]) if len(sys.argv) > 5 else 0.8
ni = 17 - f
assert len(corners) + nB + nR + nT + nL == f
CB = {'BL': (0, D, 0, D), 'BR': (L - D, L, 0, D), 'TR': (L - D, L, L - D, L), 'TL': (0, D, L - D, L)}
SB = {'B': (D, L - D, 0, D), 'R': (L - D, L, D, L - D), 'T': (D, L - D, L - D, L), 'L': (0, D, D, L - D)}
classes = [dict(n=ni, boxes=[(D, L - D, D, L - D)])]
for c in corners:
    classes.append(dict(n=1, boxes=[CB[c]]))
for w, n in zip('BRTL', (nB, nR, nT, nL)):
    if n:
        classes.append(dict(n=n, boxes=[SB[w]]))
ths = np.radians(np.arange(0, 45 + 1e-9, step))
ivs = [dict(t=np.tan(t / 2), B=0.9998, r=(np.cos(t) + np.sin(t)) / 2) for t in ths]
t0 = time.time()
import os
keep = set(pickle.load(open(os.environ["KEEP"], "rb"))) if os.environ.get("KEEP") else None
S, Sm, parent = untied_systems(L, keep)
lp = UntiedClassLP(S, Sm, L, classes, ivs)
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    for box in cl['boxes']:
        for _ in range(150):
            th = rng.uniform(-np.pi / 4, np.pi / 4); r = (abs(np.cos(th)) + abs(np.sin(th))) / 2
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), th), 0.4999)
print('setup', time.time() - t0, flush=True)
M = lp.loop(verbose=True, every=5)
print('RESULT pattern', corners, (nB, nR, nT, nL), 'max interior mass %.6f need %d margin %+.6f time %.0f' % (M, ni, M - ni, time.time() - t0), flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'placements': lp.placements, 'mu': lp.mu, 'classes': classes}, open(f'untied_{f}_{"".join(corners) or "none"}_{nB}{nR}{nT}{nL}.pkl', 'wb'))
