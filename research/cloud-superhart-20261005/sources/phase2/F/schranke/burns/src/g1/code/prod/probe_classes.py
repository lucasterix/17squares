"""Capped IPM untied LP for an arbitrary class specification (numerical probe).
spec JSON: {"classes": [{"name", "n", "boxes": [[x0,x1,y0,y1] floats or rational strings]}]}
(all angles).  Prints the LP value (max class-0 mass) and the float exclusion status.
Usage: KEEP=... python3 probe_classes.py spec.json [warm rows pickles, comma separated]"""
import sys, os, json, time, pickle
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems
from capped_lp import CappedLP, run_capped
import run_untied_cert as ruc

T = F(4675530093604551, 10**15); L = float(T)
spec = json.load(open(sys.argv[1]))
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
S, Sm, par = untied_systems(L, keep)
fcl = [dict(n=c['n'], boxes=[tuple(float(F(v)) if isinstance(v, str) else float(v) for v in b) for b in c['boxes']]) for c in spec['classes']]
ivs = make_intervals(0, ruc.THI, F(1, 6000))
lp = CappedLP(S, Sm, L, fcl, ivs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
rng = np.random.default_rng(0)
if len(sys.argv) > 2:
    for fn in sys.argv[2].split(','):
        d = pickle.load(open(fn, 'rb'))
        for (ci, p, b) in d['placements']:
            for j, c in enumerate(fcl):
                if any(bx[0] - 1e-12 <= p[0] <= bx[1] + 1e-12 and bx[2] - 1e-12 <= p[1] <= bx[3] + 1e-12 for bx in c['boxes']):
                    lp.add_row(j, p, b); break
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(300):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']; sg = 1 if rng.random() < 0.5 else -1
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * iv['theta']), iv['b'])
need = fcl[0]['n']
t0 = time.time()
status, M, info = run_capped(lp, need)
print('RESULT', sys.argv[1], status, 'LP value %.6f need %d' % (M, need), {k: v for k, v in info.items() if k != 'mins'}, 'time %.0f' % (time.time() - t0), flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'placements': lp.placements, 'mu': lp.mu, 'M': M, 'status': status}, open(sys.argv[1].replace('.json', '_probe.pkl'), 'wb'))
