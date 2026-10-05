"""Fine-interval (1/6000) untied probe with the fast cutting-plane loop.
spec JSON as probe_untied.py: classes with n, boxes (floats), optional tilt [t0,t1] deg,
optional signs [1,-1].  Prints the converged max class-0 mass; saves w, G, rows.
Usage: KEEP=... python3 probe_fine.py spec.json [width]"""
import sys, os, json, time, pickle, math
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP
T = F(4675530093604551, 10**15); L = float(T); THI = F(20711, 50000)
spec = json.load(open(sys.argv[1]))
width = F(sys.argv[2]) if len(sys.argv) > 2 else F(1, 6000)
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
S, Sm, parent = untied_systems(L, keep)

def tq(deg):
    if deg >= 45: return THI
    return F(round(math.tan(math.radians(deg) / 2) * 10**6), 10**6)

classes = []
for c in spec['classes']:
    t0, t1 = c.get('tilt', [0, 45])
    ivs = make_intervals(tq(t0), tq(t1), width)
    signs = c.get('signs', [1, -1])
    classes.append(dict(n=c['n'], boxes=[tuple(b) for b in c['boxes']], ivs=ivs, mirrors=tuple(s < 0 for s in signs)))
lp = UntiedClassLP(S, Sm, L, classes, classes[0]['ivs'])
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    for box in cl['boxes']:
        for _ in range(150):
            iv = cl['ivs'][rng.integers(len(cl['ivs']))]; r = iv['rf']
            mir = cl['mirrors'][rng.integers(len(cl['mirrors']))]
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), (-1 if mir else 1) * iv['theta']), iv['b'])
t0 = time.time()
M = lp.loop_fast(verbose=True, every=10)
need = spec['classes'][0]['n']
print('RESULT', sys.argv[1], 'fine max class0 mass %.6f need %d margin %+.6f G %s time %.0f' % (M, need, M - need, np.round(lp.G, 4), time.time() - t0), flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'placements': lp.placements, 'mu': lp.mu, 'gidx': S.gidx}, open(sys.argv[1].replace('.json', '_fine.pkl'), 'wb'))
