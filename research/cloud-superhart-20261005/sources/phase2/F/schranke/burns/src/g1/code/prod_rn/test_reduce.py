import sys, json, time, math, pickle, numpy as np
import bnb
from sweep_ext import extent
rundir = sys.argv[1]; lid = sys.argv[2]
bnb.init_worker('keep_orbits_v1.pkl', rundir)
G = bnb.G
root = json.load(open(rundir + '/root.json'))
classes = root['classes']
w = np.load(rundir + '/lib/%s.npy' % lid)
W = {o: float(w[o]) for o in np.nonzero(w > 0)[0]}
Mw = float(G['S'].cost @ w)
t0 = time.time()
gam = []
for c in classes:
    gam.append(bnb.class_min_float(bnb.fclass(c), W))
tot = sum(c['n'] * g for c, g in zip(classes, gam))
gap = Mw * (1 + bnb.SAFETY) - tot
print('Mw %.4f sum n*Gamma %.4f gap %.4f (%.1fs)' % (Mw, tot, gap, time.time() - t0), flush=True)
for c, g in zip(classes, gam):
    fc = bnb.fclass(c); thr = g + gap
    bb = [1e9, -1e9, 1e9, -1e9]; feas = {1: [], -1: []}
    for sg in c['signs']:
        sysx = G['Sm'] if sg < 0 else G['S']
        for k, iv in zip(range(c['k0'], c['k1']), fc['ivs']):
            r = extent(sysx, W, bnb.LF, iv, fc['boxes'][0], sg < 0, thr)
            if r is None or r[1] is None:
                continue
            x0, x1, y0, y1 = r[1]
            bb = [min(bb[0], x0), max(bb[1], x1), min(bb[2], y0), max(bb[3], y1)]
            feas[sg].append(k)
    fb = bnb.fbox(c)
    rng = {sg: (bnb.k_to_deg(min(v)), bnb.k_to_deg(max(v) + 1)) if v else None for sg, v in feas.items()}
    print('%-4s n=%d Gamma=%.4f box %s -> [%.3f,%.3f]x[%.3f,%.3f]  tilt+ %s tilt- %s' % (c['name'], c['n'], g, tuple(round(v, 3) for v in fb), bb[0], bb[1], bb[2], bb[3],
          tuple(round(v, 1) for v in rng[1]) if rng.get(1) else None, tuple(round(v, 1) for v in rng[-1]) if rng.get(-1) else None), flush=True)
print('time %.0f' % (time.time() - t0))
