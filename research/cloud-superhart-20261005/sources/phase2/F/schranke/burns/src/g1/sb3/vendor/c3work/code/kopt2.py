"""Kleddamag features + line-capacity features, weight re-optimisation at side L."""
import sys, time, pickle
import numpy as np
from scipy.spatial import cKDTree
from kopt import OrbitSystem, ReOpt, scaled_system, orbits_from_cert
from kload import load, GenFS
from linefeat import add_line_terms, line_site_positions

class OrbitSystem2(OrbitSystem):
    def __init__(self, xy, orbits):
        self.xy = np.asarray(xy, float)
        self.tree = cKDTree(self.xy)
        self.orbits = orbits
        self.fs = GenFS(self.xy)
        self.site_imgs = {}
        for o, ob in enumerate(orbits):
            for im in ob['images']:
                if ob['kind'] == 'line':
                    add_line_terms(self.fs, im, ob['k'], o)
                else:
                    self.fs.add_rule(im, ob['k'], ob['coeffs'], ob['masks'], o)
                for s in im:
                    self.site_imgs.setdefault(s, []).append((o, im))
        self.cost = np.array([len(ob['images']) * ob['budget'] for ob in orbits], float)

    def fires(self, ob, im, cap):
        if ob['kind'] == 'line':
            return sum(1 for s in im if s in cap) >= ob['k']
        return OrbitSystem.fires(self, ob, im, cap)

def build_with_lines(Lnew, heights, delta, ks, base=True):
    c, xy, weights, triggers, tw, Ln, A = load()
    orbs = orbits_from_cert(c, weights, triggers, tw) if base else []
    xy2 = (Lnew / 2) + (xy - Ln / 2) * (Lnew / Ln)
    if not base:
        xy2 = np.zeros((0, 2))
    pts = [tuple(p) for p in xy2]
    for h in heights:
        lines = [line_site_positions(Lnew, h, delta, True), line_site_positions(Lnew, Lnew - h, delta, True),
                 line_site_positions(Lnew, h, delta, False), line_site_positions(Lnew, Lnew - h, delta, False)]
        # dedupe for h = L/2
        uniq = []
        for ln in lines:
            if not any(np.allclose(ln, u) for u in uniq):
                uniq.append(ln)
        ims = []
        for ln in uniq:
            idxs = []
            for p in ln:
                pts.append(tuple(p)); idxs.append(len(pts) - 1)
            ims.append(tuple(idxs))
        n = len(ims[0])
        for k in ks:
            orbs.append(dict(kind='line', images=ims, k=k, coeffs=(), masks=(), budget=n // k, w0=0))
    return OrbitSystem2(np.array(pts), orbs), orbs

if __name__ == '__main__':
    Lnew = float(sys.argv[1]); nth = int(sys.argv[2]); tag = sys.argv[3]
    delta = 0.05
    heights = [0.03, 0.1, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, Lnew / 2]
    ks = [19, 20, 21, 25, 30]
    base = (sys.argv[4] != 'nobase') if len(sys.argv) > 4 else True
    osys, orbs = build_with_lines(Lnew, heights, delta, ks, base=base)
    print('orbits', len(orbs), 'sites', len(osys.xy), flush=True)
    from reopt_inc import ReOptInc
    ro = ReOptInc(osys, Lnew)
    rng = np.random.default_rng(0)
    for _ in range(300):
        th = rng.uniform(0, np.pi / 4); r = (np.cos(th) + np.sin(th)) / 2
        ro.add((rng.uniform(r, Lnew - r), rng.uniform(r, Lnew - r), th))
    thetas = np.linspace(0, np.pi / 4, nth)
    t0 = time.time()
    M = ro.loop(thetas)
    wl = sum(ro.w[o] * osys.cost[o] for o, ob in enumerate(orbs) if ob['kind'] == 'line')
    print('RESULT L', Lnew, 'M*', M, 'line budget share', wl, 'rows', len(ro.P), 'time', time.time() - t0, flush=True)
    pickle.dump({'L': Lnew, 'w': ro.w, 'P': ro.P, 'mu': ro.mu}, open(f'kopt2_{tag}.pkl', 'wb'))
