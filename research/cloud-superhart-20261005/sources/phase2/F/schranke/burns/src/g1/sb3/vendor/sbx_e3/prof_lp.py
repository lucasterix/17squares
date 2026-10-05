import time, pickle, json, numpy as np
from fractions import Fraction as F
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP
import run_untied_cert as ruc
from untied_warm import load_library, add_library
T = F(4675530093604551, 10**15); L = float(T)
keep = set(pickle.load(open('keep_orbits_v1.pkl', 'rb')))
t = time.time(); S, Sm, par = untied_systems(L, keep); print('systems', time.time() - t, flush=True)
spec = json.load(open('probe_e1pattern.json'))
fcl = [dict(n=c['n'], boxes=[tuple(b) for b in c['boxes']]) for c in spec['classes']]
names = [c['name'] for c in spec['classes']]
t = time.time(); ivs = make_intervals(0, ruc.THI, F(1, 6000)); print('intervals', time.time() - t, flush=True)
lp = UntiedClassLP(S, Sm, L, fcl, ivs); lp.age = []
t = time.time(); n = add_library(lp, names, load_library(['probe_e1pattern_fine.pkl'])); print('rows', n, 'build', time.time() - t, flush=True)
t = time.time(); M = lp.solve_track(); print('cold solve', M, time.time() - t, flush=True)
W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}; print('nonzero w', len(W))
t = time.time(); cnt = 0; nv = 0
for ci, cl in enumerate(lp.classes):
    g = 1.0 if ci == 0 else lp.G[ci]
    for box in cl['boxes']:
        for mirror in (False, True):
            for iv in lp.ivs[0::16]:
                r = lp.sweep(iv, box, mirror, W, g - 1e-7, 3); cnt += 1; nv += len(r)
print('sweeps', cnt, 'viol', nv, time.time() - t, flush=True)
# add 600 random-ish rows and re-solve
rng = np.random.default_rng(1)
for _ in range(600):
    ci = rng.integers(len(fcl)); box = fcl[ci]['boxes'][0]; iv = ivs[rng.integers(len(ivs))]; r = iv['rf']
    x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
    if x0 <= x1 and y0 <= y1:
        lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']); lp.age.append(0)
t = time.time(); M = lp.solve_track(); print('warm solve after +600', M, time.time() - t, flush=True)
nnz = [np.count_nonzero(S.row(p, b)) for (ci, p, b) in lp.placements[:200]]
print('avg nnz per row', np.mean(nnz))
