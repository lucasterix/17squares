import os, sys, time, json, math
import numpy as np
os.environ['LP_SOLVER'] = sys.argv[1]
import tbnb
tbnb.init_worker('tbnb_3333')
root = json.load(open('tbnb_3333/root.json'))
classes = root['cases'][0]
from tied_lp import TiedCappedLP
order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
fcs = [tbnb.fclass(classes[i]) for i in order]
lp = TiedCappedLP(tbnb.G['S'], tbnb.LF, fcs)
rng = np.random.default_rng(1)
for j, fc in enumerate(fcs):
    box = fc['box']
    for _ in range(120):
        iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
        x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
        if x0 <= x1 and y0 <= y1:
            lp.add_row(j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b'])
t0 = time.time(); M = lp.solve(); t1 = time.time()
nz = int((lp.w > 0).sum())
print(sys.argv[1], 'solve %.2fs' % (t1 - t0), 'obj', M, 'nonzero w', nz, 'of', lp.K, flush=True)
W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
t2 = time.time(); n = 0
for ci, cl in enumerate(lp.classes):
    for iv in cl['ivs'][0::16]:
        lp.sweep(iv, cl['box'], False, W, 1e300, 3); n += 1
print('stride-16 separation: %d sweeps in %.1fs' % (n, time.time() - t2), flush=True)
