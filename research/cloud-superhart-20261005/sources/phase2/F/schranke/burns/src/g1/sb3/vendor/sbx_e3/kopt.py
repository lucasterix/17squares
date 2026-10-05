"""Re-optimise weights of a (Kleddamag-type) orbit feature system at container side L,
with optional restrictions.  Numerical (float) cutting-plane LP with exact sweeps.

Restrictions supported (all as extra 'forbidden' or 'class' structure):
  - forbid_points: list of (x,y): placements whose PARENT interior contains the point are
    excluded (implemented by a huge penalty box in the sweep, parent-sized open box).
"""
import sys, json, time, pickle
from fractions import Fraction as F
import numpy as np
import highspy
from scipy.spatial import cKDTree
from kload import load, GenFS
from sweep import multi_charge, legal_lines

class OrbitSystem:
    def __init__(self, xy, orbits):
        """orbits: list of dict(kind='pt'|'thr', images=[tuple sites], k, coeffs, masks, budget)"""
        self.xy = np.asarray(xy, float)
        self.tree = cKDTree(self.xy)
        self.orbits = orbits
        self.fs = GenFS(self.xy)
        self.site_imgs = {}
        for o, ob in enumerate(orbits):
            for im in ob['images']:
                self.fs.add_rule(im, ob['k'], ob['coeffs'], ob['masks'], o)
                for s in im:
                    self.site_imgs.setdefault(s, []).append((o, im))
        self.cost = np.array([len(ob['images']) * ob['budget'] for ob in orbits], float)

    def fires(self, ob, im, cap):
        m = [s in cap for s in im]
        if ob['masks']:
            n = len(im)
            return any(all(((mk >> i) & 1) == 0 or m[i] for i in range(n)) for mk in ob['masks'])
        return sum(c for c, mm in zip(ob['coeffs'], m) if mm) >= ob['k']

    def row(self, p, b):
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        J = np.array(self.tree.query_ball_point((cx, cy), b * np.sqrt(2) + 1e-9), dtype=np.int64)
        row = np.zeros(len(self.orbits))
        if len(J) == 0:
            return row
        dx = self.xy[J, 0] - cx; dy = self.xy[J, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        cap = set(J[(np.abs(u) <= b) & (np.abs(v) <= b)].tolist())
        seen = set()
        for sidx in cap:
            for (o, im) in self.site_imgs.get(sidx, []):
                if (o, im) in seen:
                    continue
                seen.add((o, im))
                if self.fires(self.orbits[o], im, cap):
                    row[o] += 1
        return row

def orbits_from_cert(c, weights, triggers, tw):
    orbs = []
    # point orbits: consecutive points per orbit as built by expand
    D = c['coordinate_denominator']; LD = int(F(c['L']) * D)
    idx = 0
    for x, y, w in c['point_orbits']:
        oo = sorted({(a, b) for u, v in [(x, y), (y, x)] for a in (u, LD - u) for b in (v, LD - v)})
        ims = [(idx + j,) for j in range(len(oo))]
        orbs.append(dict(kind='pt', images=ims, k=1, coeffs=(1,), masks=(), budget=1, w0=w))
        idx += len(oo)
    t = 0
    for entry in c['threshold_orbits']:
        g = entry['sets']; n = len(g)
        tri, k, coeff, rules = triggers[t]
        ims = [tuple(triggers[t + j][0]) for j in range(n)]
        bud = 1 if rules else sum(coeff) // k
        orbs.append(dict(kind='thr', images=ims, k=k, coeffs=tuple(coeff), masks=tuple(rules), budget=bud, w0=entry['weight']))
        t += n
    assert t == len(triggers)
    return orbs

class ReOpt:
    def __init__(self, osys, L, b=0.4999, forbid=()):
        self.S = osys; self.L = L; self.b = b
        self.forbid = list(forbid)
        self.P = []; self.R = []
        self.w = None

    def add(self, p):
        self.P.append(p); self.R.append(self.S.row(p, self.b))

    def solve(self):
        K = len(self.S.orbits)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'ipm'); h.setOptionValue('run_crossover', 'off')
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), self.S.cost)
        for r in self.R:
            nz = np.nonzero(r)[0]
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), r[nz])
        h.run()
        sol = h.getSolution()
        self.w = np.maximum(np.array(sol.col_value), 0.0)
        self.mu = np.array(sol.row_dual)
        return float(self.S.cost @ self.w)

    def weights_dict(self):
        W = {o: float(self.w[o]) for o in range(len(self.S.orbits)) if self.w[o] > 0}
        return W

    def sweep(self, thetas, K=6, thr=1.0 - 1e-7):
        W = self.weights_dict()
        fs = self.S.fs
        out = []
        for th in thetas:
            r = 0.5 * (np.cos(th) + np.sin(th))
            extra = None
            if self.forbid:
                # forbidden open parent boxes around points: add big weight boxes in rotated coords
                c, s = np.cos(th), np.sin(th)
                extra = []
                for (x, y) in self.forbid:
                    uu = c * x + s * y; vv = -s * x + c * y
                    extra.append((uu - 0.5, uu + 0.5, vv - 0.5, vv + 0.5, 1e6))
            out.extend(multi_charge_extra(fs, W, self.L, th, self.b, r, thr, K, extra))
        return out

    def loop(self, thetas, maxit=300, verbose=True, K=6):
        M = None
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            res = self.sweep(thetas, K=K)
            viol = [p for v, p in res if v < 1 - 1e-7]
            gmin = min(v for v, p in res) if res else np.inf
            if verbose and (it % 5 == 0 or not viol):
                print(f'  it {it} M={M:.5f} rows={len(self.P)} min={gmin:.5f} viol={len(viol)} t={time.time()-t0:.1f}', flush=True)
            if not viol:
                break
            for p in viol:
                self.add(p)
        return M

def multi_charge_extra(fs, W, L, th, b, r, thr, K, extra):
    from sweep import sweep_multi
    u0, u1, v0, v1, w = fs.boxes(th, b, W)
    if extra:
        E = np.array(extra)
        # open forbidden boxes: shrink slightly so that boundary placements stay allowed
        eps = 1e-9
        u0 = np.concatenate([u0, E[:, 0] + eps]); u1 = np.concatenate([u1, E[:, 1] - eps])
        v0 = np.concatenate([v0, E[:, 2] + eps]); v1 = np.concatenate([v1, E[:, 3] - eps])
        w = np.concatenate([w, E[:, 4]])
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    from sweep import add_sentinel
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    from sweep import legal_point_in_cell
    fb = np.array([(e[0] + e[1]) / 2 for e in []]) if False else None
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r)
            if p is not None:
                out.append((val, p))
    return out

def scaled_system(Lnew):
    c, xy, weights, triggers, tw, Ln, A = load()
    orbs = orbits_from_cert(c, weights, triggers, tw)
    cen = Ln / 2
    xy2 = cen + (xy - cen) * (Lnew / Ln) if Lnew != Ln else xy
    xy2 = (Lnew / 2) + (xy - cen) * (Lnew / Ln)
    return OrbitSystem(xy2, orbs), orbs

if __name__ == '__main__':
    Lnew = float(sys.argv[1]); nth = int(sys.argv[2])
    tag = sys.argv[3] if len(sys.argv) > 3 else 'k'
    forbid = []
    if len(sys.argv) > 4 and sys.argv[4] != '-':
        a = float(sys.argv[4])
        forbid = [(a, a), (Lnew - a, a), (a, Lnew - a), (Lnew - a, Lnew - a)]
    osys, orbs = scaled_system(Lnew)
    from reopt_inc import ReOptInc
    ro = ReOptInc(osys, Lnew, forbid=forbid)
    # seed with certificate weights evaluation placements: random
    rng = np.random.default_rng(0)
    for _ in range(300):
        th = rng.uniform(0, np.pi / 4); r = (np.cos(th) + np.sin(th)) / 2
        ro.add((rng.uniform(r, Lnew - r), rng.uniform(r, Lnew - r), th))
    thetas = np.linspace(0, np.pi / 4, nth)
    t0 = time.time()
    M = ro.loop(thetas)
    print('RESULT L', Lnew, 'forbid', forbid[:1], 'M*', M, 'rows', len(ro.P), 'time', time.time() - t0, flush=True)
    pickle.dump({'L': Lnew, 'w': ro.w, 'P': ro.P, 'mu': ro.mu, 'forbid': forbid}, open(f'kopt_{tag}.pkl', 'wb'))
