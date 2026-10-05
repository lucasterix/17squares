"""Grid-level untied LP probe for arbitrary class specs (exploration).
spec JSON: {"classes":[{"name","n","boxes":[[x0,x1,y0,y1],..] (floats, unit units at side U),
            "tilt":[t0,t1] deg (optional, default [0,45]), "signs":[1,-1] (optional: +theta / -theta)}]}
class 0 maximised.  Usage: KEEP=... python3 probe_untied.py spec.json [step_deg]"""
import sys, os, json, time, pickle
import numpy as np
from untied_lp import untied_systems, UntiedClassLP
L = 4.675530093604551
spec = json.load(open(sys.argv[1]))
step = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
S, Sm, parent = untied_systems(L, keep)
classes = []
for c in spec['classes']:
    t0, t1 = c.get('tilt', [0, 45])
    n = max(2, int(round((t1 - t0) / step)) + 1)
    ths = np.radians(np.linspace(t0, t1, n))
    ivs = [dict(t=np.tan(t / 2), B=0.9998, r=(np.cos(t) + np.sin(t)) / 2) for t in ths]
    signs = c.get('signs', [1, -1])
    classes.append(dict(n=c['n'], boxes=[tuple(b) for b in c['boxes']], ivs=ivs,
                        mirrors=tuple(s < 0 for s in signs)))
lp = UntiedClassLP(S, Sm, L, classes, classes[0]['ivs'])
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    for box in cl['boxes']:
        for _ in range(150):
            iv = cl['ivs'][rng.integers(len(cl['ivs']))]; th = 2 * np.arctan(iv['t'])
            sg = -1 if (cl['mirrors'] == (True,) or (len(cl['mirrors']) == 2 and rng.random() < 0.5)) else 1
            r = (np.cos(th) + np.sin(th)) / 2
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * th), 0.4999)
t0 = time.time()
M = lp.loop(verbose=True, every=10)
need = spec['classes'][0]['n']
print('RESULT', sys.argv[1], 'max class0 mass %.6f need %d margin %+.6f time %.0f' % (M, need, M - need, time.time() - t0), flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'placements': lp.placements, 'mu': lp.mu}, open(sys.argv[1].replace('.json', '_probe.pkl'), 'wb'))
