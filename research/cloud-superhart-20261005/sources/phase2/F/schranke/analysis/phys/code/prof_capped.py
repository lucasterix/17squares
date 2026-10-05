import sys, time, json, pickle, numpy as np
from fractions import Fraction as F
from interval_lp import make_intervals
from untied_lp import untied_systems
import run_untied_cert as ruc
from capped_lp import CappedLP
T = F(4675530093604551, 10**15); L = float(T)
keep = set(pickle.load(open('keep_orbits_v1.pkl', 'rb')))
S, Sm, par = untied_systems(L, keep)
spec = json.load(open(sys.argv[1]))
fcl = ruc.float_classes(spec)
ivs = make_intervals(0, ruc.THI, F(1, 6000))
lp = CappedLP(S, Sm, L, fcl, ivs)
rng = np.random.default_rng(0)
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(150):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']; sg = 1 if rng.random() < 0.5 else -1
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * iv['theta']), iv['b'])
off = 0; s_ = 16
for it in range(int(sys.argv[2])):
    t0 = time.time(); M = lp.solve(); ts = time.time() - t0
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
    t0 = time.time(); cands = []
    for ci, cl in enumerate(lp.classes):
        g = 1.0 if ci == 0 else lp.G[ci]
        for box in cl['boxes']:
            for mirror in (False, True):
                for iv in lp.ivs[off::s_]:
                    for v, p in lp.sweep(iv, box, mirror, W, g - 1e-7, 3):
                        if v < g - 1e-7:
                            cands.append((v - g, ci, p, iv['b']))
    tw = time.time() - t0
    cands.sort(key=lambda t: t[0])
    t0 = time.time()
    for _, ci, p, b in cands[:600]:
        lp.add_row(ci, p, b)
    ta = time.time() - t0
    print(f'it {it} obj={M:.4f} rows={lp.nrows} nw={len(W)} solve={ts:.1f}s sweep={tw:.1f}s addrows={ta:.1f}s', flush=True)
    off = (off + 1) % s_
