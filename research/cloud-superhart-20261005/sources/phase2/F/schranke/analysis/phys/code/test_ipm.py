import sys, time, pickle, json, numpy as np
from fractions import Fraction as F
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP
import run_untied_cert as ruc
from untied_warm import load_library, add_library
mode = sys.argv[1]; tag = sys.argv[2]; nit = int(sys.argv[3])
T = F(4675530093604551, 10**15); L = float(T)
keep = set(pickle.load(open('keep_orbits_v1.pkl', 'rb')))
S, Sm, par = untied_systems(L, keep)
spec = json.load(open(tag + '.json'))
fcl = ruc.float_classes(spec); names = [c['name'] for c in spec['classes']]
ivs = make_intervals(0, ruc.THI, F(1, 6000))
lp = UntiedClassLP(S, Sm, L, fcl, ivs); lp.age = []
import highspy
CAP = float(sys.argv[6]) if len(sys.argv) > 6 else 300.0
idx = np.nonzero(S.cost)[0].astype(np.int32)
lp.h.addRow(-highspy.kHighsInf, CAP, len(idx), idx, S.cost[idx].astype(float))
WMAX = float(sys.argv[7]) if len(sys.argv) > 7 else 1e30
if WMAX < 1e29:
    lp.h.changeColsBounds(lp.K, np.arange(lp.K, dtype=np.int32), np.zeros(lp.K), np.full(lp.K, WMAX))
if mode.startswith('ipm'):
    lp.h.setOptionValue('solver', 'ipm'); lp.h.setOptionValue('run_crossover', 'off')
if 'warm' in mode:
    add_library(lp, names, load_library(['probe_e1pattern_fine.pkl']))
rng = np.random.default_rng(0)
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(int(sys.argv[5]) if len(sys.argv) > 5 else 150):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']; sg = 1 if rng.random() < 0.5 else -1
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * iv['theta']), iv['b'])
need = fcl[0]['n']; s_ = 16; off = 0; cap = int(sys.argv[4]) if len(sys.argv) > 4 else 600
t00 = time.time()
for it in range(nit):
    t0 = time.time(); M = lp.solve(); ts = time.time() - t0; ms = lp.h.modelStatusToString(lp.h.getModelStatus()); inf_ = lp.h.getInfo()
    W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 1e-9}
    t0 = time.time(); cands = []
    for ci, cl in enumerate(lp.classes):
        g = 1.0 if ci == 0 else lp.G[ci]
        for box in cl['boxes']:
            for mirror in (False, True):
                for iv in lp.ivs[off::s_]:
                    for v, p in lp.sweep(iv, box, mirror, W, g - 1e-7, 3):
                        if v < g - 1e-7: cands.append((v - g, ci, p, iv['b']))
    tw = time.time() - t0
    cands.sort(key=lambda t: t[0])
    for _, ci, p, b in cands[:cap]: lp.add_row(ci, p, b)
    print(f'{mode} it {it} status={ms} pinf={inf_.num_primal_infeasibilities} dinf={inf_.num_dual_infeasibilities} obj={M:.5f} nw={len(W)} rows={lp.nrows} viol={len(cands)} worst={cands[0][0] if cands else 0:.3f} solve={ts:.1f}s sweep={tw:.1f}s total={time.time()-t00:.0f}', flush=True)
    off = (off + 1) % s_
    if it % 5 == 4:
        from bnb import SAFETY
        tc = time.time(); Wf = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}; Mw = float(S.cost @ lp.w); tot = 0; mins = []
        for ci, cl in enumerate(lp.classes):
            m = 1e300
            for box in cl['boxes']:
                for mirror in (False, True):
                    for iv in lp.ivs:
                        for v, p in lp.sweep(iv, box, mirror, Wf, 1e300, 1): m = min(m, v)
            mins.append(m); tot += cl['n'] * m
        print('  CHECK it', it, 'sum n*min', round(tot, 4), 'cost', round(Mw, 4), 'mins', [round(x, 3) for x in mins], 'excluded', tot > Mw, 'secs', round(time.time() - tc), flush=True)
        if tot > Mw * 1.001: print('EXCLUDED at it', it); break
